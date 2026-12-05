# Dowody – laboratorium 9

## Przygotowanie środowiska

```
docker compose build web          -> Image ochrona-danych-lab09:local Built
docker compose up -d web          -> Container pliki-dla-studentow-web-1 Started
docker compose exec web httpd -t  -> Syntax OK
docker compose exec web curl -sS http://localhost:8080/
                                  -> <h1>Laboratorium 9: serwer działa</h1>
docker compose run --rm narzedzia version
                                  -> OpenSSL 3.5.10 1 Dec 2026 (Library: OpenSSL 3.5.10 1 Dec 2026)
docker compose exec web httpd -v  -> Server version: Apache/2.4.71 (Unix)
```

## Zadanie 1

```
verify -CAfile ca.crt -purpose sslserver serwer.crt
serwer.crt: OK

x509 -in serwer.crt -noout -text (fragment)
Signature Algorithm: ecdsa-with-SHA256
Issuer: CN = Lab9 CA lautrec93
Validity: Not Before: Dec  5 17:51:49 2026 GMT, Not After : Jan  4 17:51:49 2027 GMT
Subject: CN = localhost
Public-Key: (256 bit), NIST CURVE: P-256
X509v3 Subject Alternative Name: DNS:localhost
X509v3 Extended Key Usage: TLS Web Server Authentication
X509v3 Key Usage: critical, Digital Signature
X509v3 Basic Constraints: critical, CA:FALSE

x509 -in ca.crt -noout -subject -ext basicConstraints,keyUsage
subject=CN = Lab9 CA lautrec93
X509v3 Basic Constraints: critical, CA:TRUE
X509v3 Key Usage: critical, Certificate Sign, CRL Sign
```

## Zadanie 2

```
httpd -t -> Syntax OK

curl --cacert /pki/ca.crt https://localhost:8443/
200
exit=0

curl https://localhost:8443/
curl: (60) SSL certificate OpenSSL verify result: unable to get local issuer certificate (20)
000
exit=60

curl --cacert /pki/ca.crt https://127.0.0.1:8443/
curl: (60) SSL: no alternative certificate subject name matches target IPv4 address '127.0.0.1'
000
exit=60

openssl s_client -connect localhost:8443 -CAfile /pki/ca.crt -verify_hostname localhost -verify_return_error -brief
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN=localhost
Hash used: SHA256
Signature type: ecdsa_secp256r1_sha256
Verification: OK
Verified peername: localhost
Negotiated TLS1.3 group: X25519MLKEM768

docker compose logs web (fragment)
AH02568: Certificate and private key localhost:443:0 configured from /pki/serwer.crt and /pki/serwer.key
::1 [05/Dec/2026:17:57:35 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="-" weryfikacja=NONE
(104)Connection reset by peer: [client ::1:49036] AH01991: SSL input filter read failed.
```

## Zadanie 3

```
verify -CAfile ca.crt -purpose sslclient klient.crt
klient.crt: OK
issuer=CN = Lab9 CA lautrec93, subject=CN = student-lautrec93
EKU: TLS Web Client Authentication; Key Usage: critical, Digital Signature; Basic Constraints: critical, CA:FALSE

httpd -t -> Syntax OK

curl --cacert /pki/ca.crt https://localhost:9443/
curl: (56) OpenSSL SSL_read: OpenSSL/3.5.10: error:0A00045C:SSL routines::tlsv13 alert certificate required, errno 0
000
exit=56

curl --cacert /pki/ca.crt --cert /pki/klient.crt --key /pki/klient.key https://localhost:9443/
200
exit=0

curl --cacert /pki/ca.crt --cert /pki/obce/klient-obcy.crt --key /pki/obce/klient-obcy.key https://localhost:9443/
curl: (56) OpenSSL SSL_read: OpenSSL/3.5.10: error:0A000418:SSL routines::tlsv1 alert unknown ca, errno 0
000
exit=56

curl --cacert /pki/ca.crt https://localhost:8443/  (port 8443 bez zmian)
200

docker compose logs web (fragment)
[client ::1:35944] AH02008: SSL library error 1 in handshake
SSL Library Error: error:0A0000C7:SSL routines::peer did not return a certificate -- No CAs known to server for verification?
::1 [05/Dec/2026:18:00:59 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="student-lautrec93" weryfikacja=SUCCESS
[client ::1:35966] AH02276: Certificate Verification: Error (20): unable to get local issuer certificate [subject: CN=klient-obcy / issuer: CN=Obce CA (fikcyjne) / ...]
SSL Library Error: error:0A000086:SSL routines::certificate verify failed
::1 [05/Dec/2026:18:00:59 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="-" weryfikacja=NONE   (port 8443)
```
