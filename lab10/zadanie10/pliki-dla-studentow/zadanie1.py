import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KLUCZ = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
PORCJA = 65536


def szyfruj_porcje(porcja):
    enc = Cipher(algorithms.AES(KLUCZ), modes.ECB()).encryptor()
    return enc.update(porcja) + enc.finalize()


if __name__ == "__main__": #musiałem to napisać w taki sposób, bo robię to na macOS i inaczej się nie uruchomi
    with open("dane.bin", "rb") as f:
        dane = f.read()
    porcje = [dane[i:i + PORCJA] for i in range(0, len(dane), PORCJA)]
    with ProcessPoolExecutor(max_workers=4) as pula:
        rownolegle = b"".join(pula.map(szyfruj_porcje, porcje))
    enc = Cipher(algorithms.AES(KLUCZ), modes.ECB()).encryptor()
    sekwencyjnie = enc.update(dane) + enc.finalize()
    print("Porównanie:", "identyczne" if rownolegle == sekwencyjnie else "różne")
    print("SHA-256:", hashlib.sha256(rownolegle).hexdigest()[:16])
    bloki = {rownolegle[i:i + 16] for i in range(0, len(rownolegle), 16)}
    print("Różne bloki:", len(bloki))