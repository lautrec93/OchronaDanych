import time
from pathlib import Path


def potega(a, k, n):
    wynik = 1
    a %= n
    while k > 0:
        if k % 2 == 1:
            wynik = wynik * a % n
        a = a * a % n
        k //= 2
    return wynik


def faktoryzuj(n):
    if n % 2 == 0:
        return 2, n // 2
    p = 3
    while p * p <= n:
        if n % p == 0:
            return p, n // p
        p += 2
    return None


dane = {}
for linia in Path("pliki-dla-studentow/male_rsa.txt").read_text(encoding="utf-8").splitlines():
    if "=" in linia:
        klucz, wartosc = linia.split("=", 1)
        dane[klucz.strip()] = wartosc
n = int(dane["n"])
e = int(dane["e"])
c = [int(x) for x in dane["c"].split(",")]

print(potega(4, 13, 497) == 445, potega(7, 0, 11) == 1)

start = time.perf_counter()
p, q = faktoryzuj(n)
czas = time.perf_counter() - start
print("p =", p, "q =", q, "p*q == n:", p * q == n)
print(f"czas faktoryzacji: {czas:.3f} s")

phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
print("d =", d, "(e*d) mod phi =", e * d % phi)

tekst = b"".join(potega(x, d, n).to_bytes(4, "big") for x in c)
print(tekst.decode("utf-8"))
