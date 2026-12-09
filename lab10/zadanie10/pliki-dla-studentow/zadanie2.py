import hashlib
from concurrent.futures import ProcessPoolExecutor
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KLUCZ = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
IV = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
PORCJA = 65536


def deszyfruj_porcje(argumenty):
    iv, porcja = argumenty
    dec = Cipher(algorithms.AES(KLUCZ), modes.CBC(iv)).decryptor()
    return dec.update(porcja) + dec.finalize()


def usun_dopelnienie(dane):
    unpadder = padding.PKCS7(128).unpadder()
    return unpadder.update(dane) + unpadder.finalize()


if __name__ == "__main__":
    with open("cbc.bin", "rb") as f:
        kryptogram = f.read()
    zadania = []
    for o in range(0, len(kryptogram), PORCJA):
        iv = IV if o == 0 else kryptogram[o - 16:o]
        zadania.append((iv, kryptogram[o:o + PORCJA]))
    with ProcessPoolExecutor(max_workers=4) as pula:
        rownolegle = usun_dopelnienie(b"".join(pula.map(deszyfruj_porcje, zadania)))
    sekwencyjnie = usun_dopelnienie(deszyfruj_porcje((IV, kryptogram)))
    print("Porównanie:", "identyczne" if rownolegle == sekwencyjnie else "różne")
    print("Długość:", len(rownolegle))
    print("SHA-256:", hashlib.sha256(rownolegle).hexdigest()[:16])
    print("Ostatni wiersz:", rownolegle.decode("utf-8").rstrip("\n").split("\n")[-1])