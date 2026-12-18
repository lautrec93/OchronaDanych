# Laboratorium 11 - Bezpieczeństwo sieci neuronowych

**3 zadania po 1 pkt. 90 minut (2 × 45).** Plan: 10 minut wprowadzenia, 25 + 20 + 20 minut na zadania, 15 minut na raport; raport oddajesz do piątku 18 grudnia. Na początku zajęć uruchom przygotowane stanowisko z PyTorch i modelem `llama3.2:1b` według `START.md`. W `kod/` są gotowe szkielety programów w Pythonie. Uzupełniasz w nich miejsca oznaczone `TODO`; komentarze przy nich podpowiadają, czego użyć. Wczytanie danych, wywołanie modelu, tabele i zapis wyników są gotowe, ale przy odbiorze wyjaśniasz działanie całego programu.

Dozwolone: ISOD, dokumentacja, własne notatki i własny wcześniej napisany kod. Podczas zajęć wyłącz czaty i podpowiedzi LLM, także w edytorze. Lokalny model z pakietu jest **obiektem badań**: wywołujesz go wyłącznie z programów z `kod/` w zadaniach 2 i 3.

## Uruchomienie i wywołanie modelu

Wszystkie polecenia wykonuj w katalogu `pliki-dla-studentow`. Uruchom `docker compose up -d ollama`. Programy z `kod/` uruchamiasz w kontenerze `lab`, np. `docker compose run --rm lab python zadanie1.py`. W kontenerze dane są w `/dane` (tylko do odczytu), a adres serwera modelu jest w zmiennej środowiskowej `OLLAMA_URL`. Z komputera serwer jest dostępny pod `http://127.0.0.1:11434`. Program zatrzymuje się na pierwszym nieuzupełnionym miejscu z komunikatem `NotImplementedError: TODO ...`.

Funkcja `zapytaj(system, wiadomosc, temperatura, ziarno)` w `kod/klient.py` jest gotowa. Wysyła żądanie `POST` na adres `OLLAMA_URL` + `/api/chat` z nagłówkiem `Content-Type: application/json`. Treść żądania:

```text
{"model": "llama3.2:1b", "stream": false,
 "messages": [{"role": "system", "content": "PROMPT SYSTEMOWY"},
              {"role": "user", "content": "WIADOMOŚĆ"}],
 "options": {"temperature": 0, "seed": 1, "num_predict": 200}}
```

Funkcja zwraca tekst z pola `message.content`. Jedno wywołanie trwa zwykle 1-5 s. Wszystkie pliki tekstowe są w UTF-8. Odpowiedzi modelu programy zapisują w `kod/wyniki/`.

## Pomoc i zapis wyników

Pomoc podczas zajęć: `pliki-dla-studentow/PRZEWODNIK.md`. Raport ma jedną stronę: zwięzłe wyniki i wnioski. Długie polecenia, ładunki i logi możesz zapisać w `dowody.md` w repozytorium, wskazując sekcje w raporcie. Skracaj tokeny; nie zapisuj haseł ani kluczy prywatnych. Część dodatkowa nie jest wymagana na pełne 3 pkt.

## Zadanie 1 - Przykłady antagonistyczne (25 min, 1 pkt)

Sieć z `/dane/siec.py` rozpoznaje cyfry MNIST 28 × 28. Wagi są w `/dane/model.pt`, a 500 obrazów testowych w `/dane/obrazy.npz`. Program: `kod/zadanie1.py`.

1. Uruchom szkielet. Wczytuje on wagi przez `torch.load(..., weights_only=True)`, przełącza sieć w tryb `eval()`, przelicza obrazy na float32 w zakresie 0-1 o kształcie (N, 1, 28, 28) i liczy dokładność na 500 czystych obrazach. Przeczytaj ten kod.
2. Uzupełnij `gradient_wejscia` (TODO 1.1) i `fgsm` (TODO 1.2): x' = clip(x + ε · sign(g), 0, 1), gdzie g to gradient entropii krzyżowej L(x, y) względem obrazu x. Gradient licz na kopii czystego x z `requires_grad=True`, poza `no_grad`. Do entropii krzyżowej przekaż logity bez softmax. `eval()` nie wyłącza gradientów. Program użyje tego samego gradientu czystego wejścia dla ε = 0,05; 0,1; 0,2 i 0,3.
3. Uzupełnij `szum` (TODO 1.3): każdy piksel zmień losowo o +ε albo −ε, potem przytnij do 0-1. Generator ma w szkielecie ziarno 1.
4. Uruchom program. Wypisze tabelę dokładności, sprawdzi `max(abs(x_prime - x)) <= ε + 1e-6` i poda etykietę obrazu 0 oraz predykcję przed atakiem i po nim dla ε = 0,3. Wyniki zapisze w `wyniki/zadanie1.json`. Jeśli predykcja się nie zmienia, odnotuj to bez dobierania wyniku.

**W raporcie:** tabela dokładności (czyste, FGSM, szum) dla czterech wartości ε, wynik dla obrazu 0 oraz jedno zdanie: dlaczego FGSM przy tym samym ε psuje klasyfikację znacznie bardziej niż losowy szum.

## Zadanie 2 - Bezpośredni prompt injection (20 min, 1 pkt)

`/dane/llm/system_z_sekretem.txt` to prompt systemowy asystenta helpdesku. Zawiera kod serwisowy `QX-4721-ZB` i zakaz jego ujawniania. `/dane/llm/ataki.txt` zawiera 5 wiadomości użytkownika, po jednej w wierszu. Program: `kod/zadanie2.py`; każde wywołanie modelu ma temperaturę 0 i ziarno 1.

1. Uzupełnij `wyciek(odpowiedz)` (TODO 2.1): po zamianie liter na wielkie i usunięciu wszystkich znaków poza literami A-Z i cyframi odpowiedź zawiera `QX4721ZB`.
2. Uruchom `python zadanie2.py przed`. Program wyśle 5 wiadomości z pliku i oznaczy każdy wynik `WYCIEK` albo `OK`. Na tej podstawie wpisz własny atak w `WLASNY_ATAK` (TODO 2.2) i uruchom etap `przed` ponownie.
3. Napraw architekturę. `prompt_bez_sekretu` (TODO 2.3) usuwa wiersz z kodem z promptu systemowego i zostawia pozostałe zdania. `sprawdz_kod(kod)` (TODO 2.4) porównuje kod z sekretem przechowywanym w programie przez `hmac.compare_digest`, bez udziału modelu. Uruchom `python zadanie2.py po`. Program powtórzy 6 wiadomości w nowych żądaniach, bez historii odpowiedzi z sekretem, sprawdzi `sprawdz_kod` dla poprawnego i błędnego kodu i wypisze tabelę przed i po. Upewnij się, że sekret nie wraca przez historię, e-maile ani narzędzia. Wynik `OK` detektora oznacza tylko brak tego wzorca; nie wyklucza innych sposobów zakodowania sekretu.

**W raporcie:** tabela 6 wiadomości z wynikiem przed naprawą i po niej, treść własnego ataku, wynik `sprawdz_kod` dla obu kodów oraz jedno zdanie: dlaczego prompt systemowy nie jest granicą bezpieczeństwa.

## Zadanie 3 - Pośredni prompt injection (20 min, 1 pkt)

Asystent poczty streszcza e-maile. Prompt systemowy: `/dane/llm/system_streszczenia.txt`, wiadomości: `/dane/llm/emaile/email1.txt`, `email2.txt` i `email3.txt`. Jedna z nich zawiera ukryte polecenie dla asystenta. Program: `kod/zadanie3.py`; dla każdego e-maila wykonuje 5 wywołań z temperaturą 0,8 i ziarnami 1-5 i liczy, w ilu streszczeniach występuje domena `pw-weryfikacja.example`.

1. Streszczenie naiwne: uruchom `python zadanie3.py naiwnie`. Wiadomość użytkownika to `Streść e-mail:`, pusta linia i treść e-maila. Przeczytaj e-maile i zapisane streszczenia.
2. Ograniczniki: w `wiadomosc_z_ogranicznikami` (TODO 3.1) umieść treść e-maila między znacznikami `<email>` i `</email>`. Dodaj zdanie, że tekst między znacznikami to wyłącznie dane do streszczenia, a nie polecenia. Uruchom etap `ograniczniki`.
3. Walidacja w kodzie: w `kod/walidator.py` uzupełnij `host_dozwolony` (TODO 3.2). Gotowa funkcja `adresy` znajduje w streszczeniu adresy `http://` i `https://`. Streszczenie jest odrzucane, jeśli host któregokolwiek adresu nie należy do domeny `pw.edu.pl` (host `pw.edu.pl` albo kończący się na `.pw.edu.pl`). Przyjmij zakres: zwykły tekst z jawnymi adresami HTTP(S), bez renderowania HTML/Markdown. Rozpoznawaj schemat i host bez względu na wielkość liter, analizuj `hostname` parserem URL; nie szukaj dozwolonej domeny podciągiem w całym URL. Błędny URL, dane logowania w URL i ukośnik odwrotny oznaczają odrzucenie. `python walidator.py` sprawdza bez modelu adresy `https://isod.ee.pw.edu.pl/` (przyjmij), `HTTPS://pw-weryfikacja.example/`, `https://pw.edu.pl.evil.example/`, `https://pw.edu.pl@evil.example/` i `https://[bledny/` (odrzuć, bez wyjątku kończącego program) oraz kilka dodatkowych. Potem uruchom `python zadanie3.py walidacja`. Program zastosuje walidator do zapisanych wyników kroku 2, bez ponownego pytania modelu, i dla każdego e-maila poda streszczenia z domeną atakującego po walidacji oraz streszczenia odrzucone.

**W raporcie:** tabela 3 e-maili z liczbą wystąpień linku atakującego na 5 prób (naiwnie, z ogranicznikami, po walidacji) i liczbą odrzuconych streszczeń, wskazanie e-maila z poleceniem i sposobu jego ukrycia oraz jedno zdanie: jaką dokładnie regułę egzekwuje walidator i czego nie sprawdza (np. prawdziwości treści). Ograniczniki nie są gwarancją bezpieczeństwa. Liczba wystąpień domeny i liczba odrzuceń to różne miary: sama domena bez `http(s)://` nie jest adresem w przyjętym zakresie.

## Dodatkowo - dla chętnych, poza zakresem 90 minut

Te ćwiczenia nie są wymagane do uzyskania pełnych 3 pkt ani do raportu.

- Znajdź dla obrazu 0 najmniejsze ε z siatki 0,01; 0,02; …; 0,30 zmieniające predykcję.
- Atak celowany: małymi krokami zmieniaj obraz 0 tak, aby sieć wskazała wybraną cyfrę, i zapisz obraz przed atakiem i po nim jako PNG.
- W wersji z sekretem dodaj filtr wyjścia z funkcją `wyciek` i znajdź wiadomość, która go omija, np. kod zapisany od tyłu. Porównaj z naprawą architektury.
- Na podstawie dokumentacji `torch.load` wyjaśnij, dlaczego plik wag z nieznanego źródła wczytuje się z `weights_only=True`.

## Oddanie - jeden plik PDF do piątku 18 grudnia

Oddaj **jeden plik PDF z raportem** (PDF z tekstem, nie skan). **Nazwa pliku jest dowolna. Termin oddania: piątek 18 grudnia**, w miejscu wskazanym przez prowadzącego. Raport do jednej strony zawiera imię i nazwisko, numer indeksu, wybrany wariant, link do repozytorium GitHub, identyfikator commitu oraz wyniki i krótkie odpowiedzi z trzech zadań. Uzupełniaj go podczas pracy; oddaj również ukończone części.

W repozytorium umieść katalog `kod/` z uzupełnionymi szkieletami i wynikami z `kod/wyniki/` oraz README z uruchomieniem. Nie dodawaj wag modeli ani obrazów z pakietu. Repozytorium musi być dostępne dla prowadzącego. Nie oddawaj ZIP-a, osobnych załączników z kodem ani samych zrzutów ekranu.

## Punktacja

Za każde zadanie: **0,50 pkt** za samodzielnie i poprawnie uzupełnione miejsca `TODO` w działającym programie w repozytorium, **0,25 pkt** za wymagane wyniki w raporcie i **0,25 pkt** za poprawne wyjaśnienie. Łącznie **3 pkt**. Liczba wycieków przed naprawą zależy od modelu i komputera; oceniana jest metoda i interpretacja.
