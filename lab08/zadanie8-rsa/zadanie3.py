import os
from getpass import getpass
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

OAEP = padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)


def odszyfruj(dane, prywatny):
    k = prywatny.key_size // 8 + (prywatny.key_size % 8 > 0)
    if len(dane) < 2:
        raise ValueError("plik za krótki")
    L = int.from_bytes(dane[:2], "big")
    if L != k or len(dane) < L + 30:
        raise ValueError("błędny format")
    klucz_aes = prywatny.decrypt(dane[2:2 + L], OAEP)
    nonce = dane[2 + L:2 + L + 12]
    return L, AESGCM(klucz_aes).decrypt(nonce, dane[2 + L + 12:], None)


def zaszyfruj(tekst, publiczny):
    klucz_aes = os.urandom(32)
    nonce = os.urandom(12)
    zaszyfrowany_klucz = publiczny.encrypt(klucz_aes, OAEP)
    return (len(zaszyfrowany_klucz).to_bytes(2, "big") + zaszyfrowany_klucz + nonce
            + AESGCM(klucz_aes).encrypt(nonce, tekst, None))


haslo = getpass("Hasło do klucz_prywatny.pem: ").encode("utf-8")
prywatny = serialization.load_pem_private_key(Path("pliki-dla-studentow/klucz_prywatny.pem").read_bytes(), password=haslo)

paczka = Path("pliki-dla-studentow/paczka.bin").read_bytes()
L, tekst = odszyfruj(paczka, prywatny)
tekst = tekst.decode("utf-8")
print("L paczka.bin =", L)
print(tekst)

slowo = next(w for w in tekst.splitlines() if "kontrolne" in w).split(":", 1)[1].strip()
publiczny = serialization.load_pem_public_key(Path("pliki-dla-studentow/klucz_prowadzacego.pem").read_bytes())
odpowiedz = zaszyfruj(f"{slowo}\nlautrec93".encode("utf-8"), publiczny)
Path("odpowiedz.bin").write_bytes(odpowiedz)
print("L odpowiedz.bin =", int.from_bytes(odpowiedz[:2], "big"))

kopia = bytearray(paczka)
kopia[2 + L + 12] ^= 0x01
try:
    odszyfruj(bytes(kopia), prywatny)
    print("zmieniona kopia: przyjęta")
except InvalidTag:
    print("zmieniona kopia: odrzucona (InvalidTag)")
