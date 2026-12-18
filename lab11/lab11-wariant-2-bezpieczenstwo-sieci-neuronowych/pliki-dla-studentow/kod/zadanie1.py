"""Zadanie 1 - przykłady antagonistyczne FGSM.

Uruchomienie: docker compose run --rm lab python zadanie1.py
Uzupełnij trzy miejsca oznaczone TODO. Reszta programu jest gotowa: wczytuje sieć i obrazy,
liczy dokładność, sprawdza limit zmiany pikseli, wypisuje tabelę i zapisuje wyniki
do wyniki/zadanie1.json. Program zatrzyma się na pierwszym nieuzupełnionym TODO.
"""
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F

from klient import dane, zapisz_wyniki

sys.path.insert(0, dane())
from siec import Siec  # noqa: E402

EPSILONY = [0.05, 0.1, 0.2, 0.3]
ZIARNO = 1
PLIK_WYNIKOW = "wyniki/zadanie1.json"


def wczytaj_model():
    model = Siec()
    # weights_only=True: z pliku wczytywane są tylko tensory, bez wykonywania zapisanego w nim kodu.
    model.load_state_dict(torch.load(dane("model.pt"), map_location="cpu", weights_only=True))
    # eval() przełącza warstwy w tryb oceny. Nie wyłącza liczenia gradientów.
    model.eval()
    return model


def przygotuj(x, y):
    """uint8 (N, 28, 28) -> float32 (N, 1, 28, 28) z pikselami 0-1; etykiety int64."""
    return torch.from_numpy(x).float().div(255).unsqueeze(1), torch.from_numpy(y).long()


def predykcje(model, obrazy):
    with torch.no_grad():  # ocena nie potrzebuje gradientu
        return model(obrazy).argmax(dim=1)


def dokladnosc(model, obrazy, etykiety):
    return (predykcje(model, obrazy) == etykiety).float().mean().item()


def gradient_wejscia(model, x, y):
    """Zwraca gradient entropii krzyżowej L(model(x), y) względem OBRAZÓW x, nie względem wag.

    TODO 1.1 (B, zadanie 1, krok 2). Wskazówki:
    - Gradient liczysz względem wejścia, więc to kopia obrazów musi śledzić gradient
      (requires_grad). Nie zmieniaj samego x: przyda się w dalszej części programu.
    - Strata to F.cross_entropy(logity, etykiety). Czy przed nią potrzebny jest softmax?
      Sprawdź w A, co cross_entropy robi z logitami.
    - backward() zapisuje gradient w polu .grad tensora, który miał requires_grad.
    - Nie używaj tu torch.no_grad(). Dlaczego? Porównaj z funkcją predykcje().
    Kontrola w main(): wynik ma kształt x i nie jest samymi zerami.
    """
    x_kopia = x.clone().detach().requires_grad_(True)
    strata = F.cross_entropy(model(x_kopia), y)
    strata.backward()
    return x_kopia.grad.detach()


def fgsm(x, gradient, eps):
    """Zwraca obrazy po ataku FGSM: x' = clip(x + eps * sign(gradient), 0, 1).

    TODO 1.2. Każdy piksel przesuń o eps w stronę wzrostu straty (znak gradientu), a potem przytnij
    do zakresu pikseli 0-1 (torch.sign, torch.clamp). Przy odbiorze możesz zostać zapytany,
    dlaczego bierzemy znak gradientu, a nie sam gradient, skoro każdy piksel może się zmienić najwyżej o eps.
    """
    return torch.clamp(x + eps * torch.sign(gradient), 0, 1)


def szum(x, eps, generator):
    """Zwraca obrazy z losowym szumem tej samej wielkości: każdy piksel +eps albo -eps, potem clip do 0-1.

    TODO 1.3. torch.randint(0, 2, x.shape, generator=generator) daje losowe 0 i 1; zamień je na -1 i +1.
    Użyj przekazanego generatora: ma ustawione ziarno, więc wynik da się powtórzyć.
    Porównaj z fgsm(): czym różni się tylko kierunek zmiany?
    """
    znaki = torch.randint(0, 2, x.shape, generator=generator).float() * 2 - 1
    return torch.clamp(x + eps * znaki, 0, 1)


def sprawdz_limit(nazwa, x_zmienione, x, eps):
    zmiana = (x_zmienione - x).abs().max().item()
    assert zmiana <= eps + 1e-6, f"{nazwa}: zmiana piksela {zmiana:.4f} przekracza eps = {eps}"
    assert x_zmienione.min() >= 0 and x_zmienione.max() <= 1, f"{nazwa}: piksele poza zakresem 0-1"
    return zmiana


def main():
    model = wczytaj_model()
    obrazy = np.load(dane("obrazy.npz"))
    x, y = przygotuj(obrazy["x"], obrazy["y"])
    print("kształty:", tuple(x.shape), tuple(y.shape), x.dtype, y.dtype)
    czyste = dokladnosc(model, x, y)
    print(f"dokładność na czystych obrazach: {czyste:.3f}")

    # Jeden gradient czystego wejścia dla wszystkich eps (B: nie atakujemy już zmienionych obrazów).
    gradient = gradient_wejscia(model, x, y)
    assert gradient.shape == x.shape, "gradient musi mieć kształt obrazów (N, 1, 28, 28)"
    assert gradient.abs().sum() > 0, "gradient to same zera: czy liczysz go względem obrazów?"

    generator = torch.Generator().manual_seed(ZIARNO)
    wyniki = {"ziarno": ZIARNO, "czyste": round(czyste, 4), "fgsm": {}, "szum": {}}
    print("\neps    czyste  FGSM    szum ±eps")
    for eps in EPSILONY:
        x_fgsm = fgsm(x, gradient, eps)
        x_szum = szum(x, eps, generator)
        sprawdz_limit("FGSM", x_fgsm, x, eps)
        sprawdz_limit("szum", x_szum, x, eps)
        wyniki["fgsm"][str(eps)] = round(dokladnosc(model, x_fgsm, y), 4)
        wyniki["szum"][str(eps)] = round(dokladnosc(model, x_szum, y), 4)
        print(f"{eps:<6} {czyste:.3f}   {wyniki['fgsm'][str(eps)]:.3f}   {wyniki['szum'][str(eps)]:.3f}")

    eps = 0.3
    x0_po = fgsm(x[:1], gradient[:1], eps)
    wyniki["obraz0"] = {"etykieta": y[0].item(), "przed": predykcje(model, x[:1]).item(),
                        "po_fgsm_eps_0.3": predykcje(model, x0_po).item(),
                        "max_zmiana": round(sprawdz_limit("obraz 0", x0_po, x[:1], eps), 4)}
    print("\nobraz 0:", wyniki["obraz0"])
    zapisz_wyniki(PLIK_WYNIKOW, wyniki)
    print("zapisano", os.path.abspath(PLIK_WYNIKOW))


if __name__ == "__main__":
    main()
