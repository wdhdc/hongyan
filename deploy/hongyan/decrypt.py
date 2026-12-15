#!/usr/bin/env python3
# 红岩记忆 —— AES-256-GCM 解密脚本
import sys, os, json, base64, hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    enc = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "data.enc")
    pwd = sys.argv[2] if len(sys.argv) > 2 else input("密码：")
    meta = json.load(open(os.path.join(os.path.dirname(os.path.abspath(enc)), "meta.json"), encoding="utf-8"))
    salt = base64.b64decode(meta["salt"])
    iv = base64.b64decode(meta["iv"])
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt,
                     iterations=meta["iterations"]).derive(pwd.encode("utf-8"))
    ct = open(enc, "rb").read()
    pt = AESGCM(key).decrypt(iv, ct, b"hongyan5")
    if hashlib.sha256(pt).hexdigest() != meta["sha256"]:
        raise SystemExit("校验失败：文件不完整")
    out = meta.get("file", "红岩记忆.zip")
    open(out, "wb").write(pt)
    print("解密完成：", out, "（", len(pt), "字节）")

if __name__ == "__main__":
    main()
