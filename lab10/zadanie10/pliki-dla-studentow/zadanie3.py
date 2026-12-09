import hashlib
import os
import statistics
import time
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KLUCZ = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
NONCE = bytes.fromhex("f0f1f2f3f4f5f6f7")
PORCJA_1 = 65536
PORCJA_3 = 1048576
ROZMIAR = 8 * 1048576
POWTORZENIA = 3


def szyfruj(o, dane):
    licznik = NONCE + (o // 16).to_bytes(8, "big")
    enc = Cipher(algorithms.AES(KLUCZ), modes.CTR(licznik)).encryptor()
    return enc.update(dane) + enc.finalize()


def szyfruj_porcje(argumenty):
    o, porcja = argumenty
    return szyfruj(o, porcja)


def rozgrzej(_):
    return len(szyfruj(0, bytes(16)))


def rownolegle(pula, dane, rozmiar_porcji):
    zadania = [(o, dane[o:o + rozmiar_porcji]) for o in range(0, len(dane), rozmiar_porcji)]
    return b"".join(pula.map(szyfruj_porcje, zadania))


def pomiar_puli(pracownicy, dane):
    t0 = time.perf_counter()
    pula = ProcessPoolExecutor(max_workers=pracownicy)
    list(pula.map(rozgrzej, range(pracownicy * 4)))
    t1 = time.perf_counter()
    wynik = rownolegle(pula, dane, PORCJA_3)
    t2 = time.perf_counter()
    pula.shutdown()
    t3 = time.perf_counter()
    return t2 - t1, t3 - t0, wynik


def mibs(czas):
    return ROZMIAR / 1048576 / czas


if __name__ == "__main__":
    with open("dane.bin", "rb") as f:
        dane = f.read()
    with ProcessPoolExecutor(max_workers=4) as pula:
        wynik_r = rownolegle(pula, dane, PORCJA_1)
    wynik_s = szyfruj(0, dane)
    print("Krok 1 porównanie:", "identyczne" if wynik_r == wynik_s else "różne")
    print("Krok 1 SHA-256:", hashlib.sha256(wynik_r).hexdigest()[:16])
    print("Krok 1 różne bloki:", len({wynik_r[i:i + 16] for i in range(0, len(wynik_r), 16)}))

    losowe = os.urandom(ROZMIAR)
    szyfruj(0, losowe[:16])
    czasy_s = []
    for _ in range(POWTORZENIA):
        t0 = time.perf_counter()
        wzorzec = szyfruj(0, losowe)
        czasy_s.append(time.perf_counter() - t0)

    print("Rdzenie:", os.cpu_count())
    print("Porcja:", PORCJA_3, "B")
    s = statistics.median(czasy_s)
    print(f"sekwencyjnie: {s * 1000:.1f} ms, {mibs(s):.0f} MiB/s")
    for pracownicy in (1, 4):
        przetwarzanie, calosc = [], []
        for _ in range(POWTORZENIA):
            p, c, wynik = pomiar_puli(pracownicy, losowe)
            if wynik != wzorzec:
                raise SystemExit(f"pula {pracownicy}: wynik różny od sekwencyjnego")
            przetwarzanie.append(p)
            calosc.append(c)
        p = statistics.median(przetwarzanie)
        c = statistics.median(calosc)
        print(f"pula {pracownicy}: przetwarzanie {p * 1000:.1f} ms, {mibs(p):.0f} MiB/s; całość {c * 1000:.1f} ms, {mibs(c):.0f} MiB/s; zgodne z sekwencyjnym")