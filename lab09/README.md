# Laboratorium 9 – CA, TLS i mTLS

Wszystkie polecenia wykonuję w katalogu `pliki-dla-studentow`. Polecenia OpenSSL uruchamiam przez `docker compose run --rm narzedzia ...` (katalog roboczy `/pki` = lokalny `pki/`). Hasło do klucza CA podaję interaktywnie i nie zapisuję go nigdzie.

## Uruchomienie środowiska

```
docker compose build web
docker compose up -d web
docker compose exec web httpd -t
docker compose run --rm narzedzia version
```

## Zadanie 1 – Lokalny urząd certyfikacji

Klucz CA zaszyfrowany hasłem (hasło podaję interaktywnie):

```
docker compose run --rm narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -aes-256-cbc -out ca.key
docker compose run --rm narzedzia req -new -x509 -key ca.key -days 30 -sha256 -subj "/CN=Lab9 CA lautrec93" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out ca.crt
```

Klucz serwera bez hasła i żądanie CSR:

```
docker compose run --rm narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out serwer.key
docker compose run --rm narzedzia req -new -key serwer.key -subj "/CN=localhost" -out serwer.csr
```

Rozszerzenia w `pki/serwer.ext`, podpisanie kluczem CA:

```
docker compose run --rm narzedzia x509 -req -in serwer.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 30 -sha256 -extfile serwer.ext -out serwer.crt
```

Weryfikacja:

```
docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslserver serwer.crt
docker compose run --rm narzedzia x509 -in serwer.crt -noout -text
```

## Zadanie 2 – HTTPS w Apache

Konfiguracja: `pliki-dla-studentow/konfiguracja/tls.conf` (Listen 8443, VirtualHost z SSLEngine on, certyfikatem i kluczem z /pki, `SSLProtocol -all +TLSv1.2 +TLSv1.3`, `CustomLog /proc/self/fd/1 tls`).

```
docker compose exec web httpd -t
docker compose restart web
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:8443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" https://localhost:8443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://127.0.0.1:8443/
docker compose exec web sh -c "openssl s_client -connect localhost:8443 -CAfile /pki/ca.crt -verify_hostname localhost -verify_return_error -brief </dev/null"
docker compose logs --tail 30 web
```

## Zadanie 3 – mTLS

Klucz i certyfikat klienta (rozszerzenia w `pki/klient.ext`), hasło CA podaję interaktywnie:

```
docker compose run --rm narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out klient.key
docker compose run --rm narzedzia req -new -key klient.key -subj "/CN=student-lautrec93" -out klient.csr
docker compose run --rm narzedzia x509 -req -in klient.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 30 -sha256 -extfile klient.ext -out klient.crt
docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslclient klient.crt
```

Konfiguracja: drugi VirtualHost na porcie 9443 w `tls.conf` (`SSLVerifyClient require`, `SSLVerifyDepth 1`, `SSLCACertificateFile /pki/ca.crt`, DocumentRoot `/usr/local/apache2/htdocs-mtls`).

```
docker compose exec web httpd -t
docker compose restart web
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:9443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt --cert /pki/klient.crt --key /pki/klient.key https://localhost:9443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt --cert /pki/obce/klient-obcy.crt --key /pki/obce/klient-obcy.key https://localhost:9443/
docker compose logs --tail 30 web
```
