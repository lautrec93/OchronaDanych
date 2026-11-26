from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32)


def weryfikuj(klucz, dane, podpis):
    try:
        klucz.verify(podpis, dane, PSS, hashes.SHA256())
        return "OK"
    except InvalidSignature:
        return "BŁĄD"


klucz_podpisu = serialization.load_pem_public_key(Path("pliki-dla-studentow/klucz_podpisu.pem").read_bytes())
for dokument in sorted(Path("pliki-dla-studentow/dokumenty").glob("*.txt")):
    podpis = dokument.with_name(dokument.name + ".sig").read_bytes()
    print(dokument.name, weryfikuj(klucz_podpisu, dokument.read_bytes(), podpis))

prywatny = rsa.generate_private_key(public_exponent=65537, key_size=3072)
publiczny = prywatny.public_key()
Path("moj_klucz_publiczny.pem").write_bytes(publiczny.public_bytes(
    serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))

tresc = "Laboratorium 8: lautrec93".encode("utf-8")
Path("podpis.txt").write_bytes(tresc)
Path("podpis.txt.sig").write_bytes(prywatny.sign(tresc, PSS, hashes.SHA256()))

publiczny = serialization.load_pem_public_key(Path("moj_klucz_publiczny.pem").read_bytes())
podpis = Path("podpis.txt.sig").read_bytes()
oryginal = Path("podpis.txt").read_bytes()
print("podpis.txt", weryfikuj(publiczny, oryginal, podpis))

kopia = bytearray(oryginal)
kopia[0] ^= 0x01
print("kopia podpis.txt (zmieniony 1 bajt)", weryfikuj(publiczny, bytes(kopia), podpis))
