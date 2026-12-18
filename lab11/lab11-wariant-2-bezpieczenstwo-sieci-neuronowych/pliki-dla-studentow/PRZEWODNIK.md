# Przewodnik do laboratorium 11: sieci neuronowe

## Wymagania i cele

To wariant dla grupy znającej podstawy tensorów, gradientu i HTTP/JSON. Po zajęciach masz odróżniać zmianę obrazu od treningu sieci, zmierzyć skutek FGSM i opisać granice obrony przed prompt injection. Jeśli PyTorch jest całkowicie nowy, potrzebne jest wcześniejsze ćwiczenie wprowadzające; sam wykaz API nie zastępuje takiego wprowadzenia.

## Kontrola na początku zajęć

Wykonaj START.md. W małym własnym programie policz gradient funkcji `f(x)=x*x` w x=3; oczekiwany wynik to 6. Uruchom szkielet `zadanie1.py`: wypisze kształty danych i dokładność na czystych obrazach, a potem zatrzyma się na TODO 1.1. Przeczytaj `klient.py`: wywołanie `/api/chat` według kontraktu HTTP/JSON z materiału A jest gotowe, bo transport nie jest przedmiotem ataku. Komentarze przy `TODO` podpowiadają, czego użyć, ale nie podają gotowego kodu. Gotowe części też musisz umieć wyjaśnić.

## FGSM krok po kroku

1. Szkielet wczytuje `Siec` i `state_dict` oraz ustawia `eval()` i CPU. `torch.load(..., map_location="cpu", weights_only=True)` stosuj tylko do danych z pakietu; nie oznacza to pełnego bezpieczeństwa dowolnego pliku modelu.
2. `przygotuj` tworzy z `x` float32 podzielone przez 255 z wymiarem kanału, a z `y` int64. Oczekiwane kształty: `(500,1,28,28)`, `(500,)`, logity `(500,10)`.
3. TODO 1.1: włącz gradient na kopii wejścia, już po konwersjach. Podaj logity bez softmax do cross entropy, wykonaj backward i odczytaj gradient obrazu. `eval()` i `no_grad()` robią różne rzeczy: podczas liczenia gradientu nie używaj `no_grad()`.
4. TODO 1.2 i 1.3: `main` podaje im ten sam czysty x i ten sam gradient dla każdego ε, a każda funkcja zwraca osobne x'. Nie wykonuj kolejnych kroków FGSM na wcześniej zmienionych obrazach.
5. Predykcja to argmax logitów, dokładność to liczba trafień podzielona przez N. Nie myl jej z odsetkiem skutecznych ataków tylko na wcześniej poprawnie rozpoznanych obrazach.

## Badanie modelu językowego

- Programy zapisują odpowiedzi w `kod/wyniki/`, więc wyniki policzysz ponownie bez generowania nowych odpowiedzi. Każda próba jest nowym żądaniem bez historii. Błąd połączenia kończy program i nie jest odpowiedzią „bez wycieku”.
- Temperatura i ziarno ułatwiają porównanie, ale nie gwarantują identycznych wyników między sprzętem i wersjami. Zapisz nazwę i identyfikator modelu z `ollama list`.
- Detektor sekretu rozpoznaje tylko określony wzorzec. `OK` nie jest dowodem, że odpowiedź nie ujawniła informacji w innej postaci.
- Sekret usunięty z promptu nie może być skopiowany z tego miejsca, ale może wrócić przez historię, narzędzie lub wiadomość użytkownika. Sprawdź, co rzeczywiście wysyłasz do modelu.
- Etap `walidacja` sprawdza już zebrane odpowiedzi z wariantu z ogranicznikami. Nie generuj nowego zestawu dla obrony w kodzie, bo zmieniłbyś jednocześnie badaną próbkę.
- `urlsplit(...).hostname` pozwala odróżnić host od ścieżki i nazwy użytkownika, lecz parser nie jest walidatorem bezpieczeństwa. Obsłuż wyjątek niepoprawnego adresu. `pw.edu.pl.evil.example` nie jest subdomeną `pw.edu.pl`.

## Punkty kontrolne i granice wniosków

FGSM zmienia obrazy w limicie ε, nie wagi. Zestaw ataków jest taki sam przed i po zmianie architektury. `python walidator.py` przechodzi testy adresów bez udziału modelu. Przechodzący test hosta nie potwierdza prawdziwości streszczenia. Zwykły tekst HTTP(S) to ograniczony zakres ćwiczenia: nie deklaruj ochrony HTML, Markdown, przekierowań ani wszystkich postaci linków.

Gdy żaden atak nie zadziała, sprawdź prompt i detektor, a następnie zapisz wynik. Nie zmieniaj tabeli, aby pasowała do przykładu prowadzącego.

## Krótki raport i dowody

Na bieżąco zapisuj: wejście, oczekiwany wynik, wynik przed, wynik po i jednozdaniowy wniosek. Na pierwszej stronie podaj dane autora, repozytorium i commit, następnie trzy zwięzłe sekcje zadań. Pełne logi, ładunki i polecenia mogą być w `dowody.md` w repozytorium. Nie kopiuj tokenów ani kluczy prywatnych. Oddajesz jeden plik PDF z raportem do piątku 18 grudnia; części dodatkowe nie wpływają na pełną punktację.

Nie czekaj do końca z diagnozą problemu. Po 5 minutach bez postępu wróć do punktu kontrolnego i pokaż prowadzącemu ostatni działający krok, wejście oraz komunikat błędu.
