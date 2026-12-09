import os
import statistics
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KLUCZ = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
NONCE = bytes.fromhex("f0f1f2f3f4f5f6f7")
PORCJA = 1048576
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


def pomiar(rodzaj, pracownicy, dane):
    with rodzaj(max_workers=pracownicy) as pula:
        list(pula.map(rozgrzej, range(pracownicy * 4)))
        t0 = time.perf_counter()
        zadania = [(o, dane[o:o + PORCJA]) for o in range(0, len(dane), PORCJA)]
        wynik = b"".join(pula.map(szyfruj_porcje, zadania))
        return time.perf_counter() - t0, wynik


if __name__ == "__main__":
    print("Rdzenie:", os.cpu_count(), "Porcja:", PORCJA, "B")
    for mib in (8, 128):
        dane = os.urandom(mib * 1048576)
        czasy = []
        for _ in range(POWTORZENIA):
            t0 = time.perf_counter()
            wzorzec = szyfruj(0, dane)
            czasy.append(time.perf_counter() - t0)
        s = statistics.median(czasy)
        print(f"{mib} MiB sekwencyjnie: {s * 1000:.1f} ms, {mib / s:.0f} MiB/s")
        for nazwa, rodzaj in (("procesy", ProcessPoolExecutor), ("wątki", ThreadPoolExecutor)):
            for pracownicy in (1, 2, 4):
                czasy = []
                for _ in range(POWTORZENIA):
                    t, wynik = pomiar(rodzaj, pracownicy, dane)
                    if wynik != wzorzec:
                        raise SystemExit(f"{nazwa} {pracownicy}: wynik różny od sekwencyjnego")
                    czasy.append(t)
                t = statistics.median(czasy)
                print(f"{mib} MiB {nazwa} {pracownicy}: {t * 1000:.1f} ms, {mib / t:.0f} MiB/s")