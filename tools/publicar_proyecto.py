#!/usr/bin/env python3
"""Publica (o actualiza) una presentación HTML en «Proyectos activos», cifrada con su contraseña.

Uso:  python3 tools/publicar_proyecto.py presentacion.html "contraseña"

La contraseña define la carpeta (p/<id>/, id = PBKDF2 de la contraseña), así que no hay
ninguna lista de proyectos en el sitio: solo quien tiene la contraseña llega al archivo.
El archivo p/<id>/m.bin es el HTML comprimido (gzip) y cifrado con AES-256-GCM
(clave PBKDF2-SHA256, 600 000 iteraciones, sal propia). Cambiar la contraseña = publicar
de nuevo con la nueva y borrar la carpeta vieja.
"""
import gzip, os, sys, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

RUTA_SAL, RUTA_IT = b"i4d-proyectos-v1", 300_000   # debe coincidir con index.html (#proyectos)
CLAVE_IT = 600_000

def ruta(pw: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), RUTA_SAL, RUTA_IT, 16).hex()

def cifrar(html: bytes, pw: str) -> bytes:
    data = gzip.compress(html, 9)
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=CLAVE_IT).derive(pw.encode())
    return b"I4D1" + CLAVE_IT.to_bytes(4, "big") + salt + iv + AESGCM(key).encrypt(iv, data, None)

if __name__ == "__main__":
    src, pw = sys.argv[1], sys.argv[2]
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    d = os.path.join(raiz, "p", ruta(pw)); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, "m.bin")
    open(out, "wb").write(cifrar(open(src, "rb").read(), pw))
    print(os.path.relpath(out, raiz), os.path.getsize(out), "bytes")
