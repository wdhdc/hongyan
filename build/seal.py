# -*- coding: utf-8 -*-
import os, sys, json, base64, hashlib, zipfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

SRC = sys.argv[1]
PWD = sys.argv[2].encode('utf-8')
OUT = sys.argv[3]
NAME = os.path.basename(SRC)
ZIPNAME = NAME  # 下载文件名

# 1. 打包
zip_path = os.path.join('/tmp', 'pack.zip')
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, dirs, files in os.walk(SRC):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, os.path.dirname(SRC))
            z.write(full, arc)
plain = open(zip_path, 'rb').read()
print('zip bytes', len(plain))

# 2. KDF + AES-GCM
salt = os.urandom(16)
iv = os.urandom(12)
ITERS = 310000
kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITERS)
key = kdf.derive(PWD)
ct = AESGCM(key).encrypt(iv, plain, b'hongyan5')

os.makedirs(OUT, exist_ok=True)
enc_path = os.path.join(OUT, 'data.enc')
with open(enc_path, 'wb') as f:
    f.write(ct)

meta = {
    "name": "红岩记忆",
    "file": "红岩记忆.zip",
    "size": len(plain),
    "sha256": hashlib.sha256(plain).hexdigest(),
    "alg": "AES-256-GCM",
    "kdf": "PBKDF2-HMAC-SHA256",
    "iterations": ITERS,
    "salt": base64.b64encode(salt).decode(),
    "iv": base64.b64encode(iv).decode(),
    "ciphertext_size": len(ct),
    "ciphertext_sha256": hashlib.sha256(ct).hexdigest(),
}
with open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print(json.dumps(meta, ensure_ascii=False, indent=2))
