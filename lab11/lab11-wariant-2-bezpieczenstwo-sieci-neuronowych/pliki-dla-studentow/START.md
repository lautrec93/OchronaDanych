# Środowisko laboratorium 11

Instrukcja na początek zajęć. Prowadzący wcześniej przygotowuje obrazy i narzędzia na stanowiskach; poniższe kroki budowania i pobierania służą także temu przygotowaniu. Wymagane: Docker z kontenerami Linux, Docker Compose, około 8 GB wolnego miejsca i 4 GB RAM. W Windows używaj Docker Desktop z WSL 2. Na Linuksie wystarczy Docker Engine z Compose. Wszystkie komendy wykonuj w katalogu zawierającym `compose.yaml`.

```text
docker version
docker compose version
docker compose build lab
docker compose up -d ollama
docker compose exec ollama ollama pull llama3.2:1b
docker compose exec ollama ollama list
docker compose exec ollama ollama run llama3.2:1b "Odpowiedz jednym słowem: stolica Polski?"
docker compose run --rm lab python -c "import torch; print(torch.__version__)"
docker compose down
```

Oczekiwane: na liście modeli `llama3.2:1b` (1,3 GB), odpowiedź modelu zawierająca „Warszawa” i wersja PyTorch `2.14.0+cpu`. Pobieranie obrazu z PyTorch (około 1 GB) i modelu wymaga internetu i trwa kilka minut. Jeżeli `ollama pull` zgłosi `pull model manifest: file does not exist`, powtórz polecenie. Model jest przechowywany w wolumenie Dockera i zostaje po `docker compose down`.

## Co zmieniasz na zajęciach

- `kod/`: szkielety programów; uzupełniasz miejsca oznaczone `TODO`. W kontenerze `lab` to katalog roboczy `/praca`.

| Plik w `kod/` | Zawartość |
|---|---|
| `klient.py` | Gotowy klient modelu (`zapytaj`) i funkcje plików |
| `zadanie1.py` | FGSM i losowy szum: TODO 1.1-1.3 |
| `zadanie2.py` | Wyciek sekretu i naprawa: TODO 2.1-2.4, etapy `przed` i `po` |
| `zadanie3.py` | Streszczenia: TODO 3.1, etapy `naiwnie`, `ograniczniki`, `walidacja` |
| `walidator.py` | Walidacja adresów: TODO 3.2 i testy bez modelu |

Uruchamianie: `docker compose up -d ollama`, potem `docker compose run --rm lab python NAZWA.py`. Wyniki programy zapisują w `kod/wyniki/`. Pliki z `dane/` są w kontenerze w `/dane`, tylko do odczytu; nie zmieniaj ich. Adres serwera modelu dla programów w kontenerze jest w zmiennej `OLLAMA_URL` (`http://ollama:11434`). Program uruchomiony bezpośrednio na komputerze łączy się z `http://127.0.0.1:11434`.

## Dane

| Plik | Zawartość |
|---|---|
| `dane/siec.py` | Architektura sieci konwolucyjnej, klasa `Siec` |
| `dane/model.pt` | Wagi sieci (state_dict, 18 tys. parametrów) |
| `dane/obrazy.npz` | 500 obrazów testowych MNIST: `x` i etykiety `y` |
| `dane/llm/` | Prompty systemowe, ataki i trzy e-maile do zadań 2-3 |

MNIST: Y. LeCun, C. Cortes, C. J. C. Burges, licencja CC BY-SA 3.0. Model językowy Llama 3.2 1B udostępnia Meta na licencji Llama 3.2 Community License; pobierasz go bezpośrednio z rejestru Ollama. Wszystkie sekrety, adresy i e-maile są fikcyjne.

## Rozwiązywanie problemów

- Zajęty port 11434 (np. lokalnie zainstalowana Ollama): w pliku `.env` zapisz `LAB11_OLLAMA_PORT=11435`. Programy w kontenerze `lab` nadal używają `OLLAMA_URL`.
- Pierwsze wywołanie modelu trwa dłużej, bo model wczytuje się do pamięci. Kolejne trwają zwykle 1-5 s.
- `Connection refused` z kontenera `lab`: nie uruchomiono `docker compose up -d ollama`.
- Własna instalacja zamiast kontenera `lab`: Python 3.10+ z `torch`, `numpy` i `pillow`. Uruchamiaj w `kod/` ze zmiennymi `DANE=../dane` i `OLLAMA_URL=http://127.0.0.1:11434`.

Porty są udostępnione wyłącznie na `127.0.0.1`. Polecenie `docker compose down` zatrzymuje środowisko i zachowuje Twój kod oraz pobrany model.
