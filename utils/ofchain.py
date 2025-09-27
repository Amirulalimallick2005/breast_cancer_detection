# utils/offchain.py
import json, time, hashlib
from cryptography.fernet import Fernet

try:
    import ipfshttpclient
except Exception:
    ipfshttpclient = None

def generate_key():
    return Fernet.generate_key()   # bytes

def encrypt_json(obj, key):
    f = Fernet(key)
    b = json.dumps(obj).encode()
    token = f.encrypt(b)
    return token

def sha256_bytes(b: bytes):
    return hashlib.sha256(b).digest()   # 32 bytes

def sha256_hex(b: bytes):
    return hashlib.sha256(b).hexdigest()

def save_to_ipfs(encrypted_bytes):
    """
    Try local IPFS node. If ipfshttpclient is unavailable or fails, 
    return None and caller can fallback to local file saving or Pinata.
    """
    if ipfshttpclient:
        try:
            client = ipfshttpclient.connect()  # requires ipfs daemon running
            cid = client.add_bytes(encrypted_bytes)
            return {"source":"ipfs","cid":cid}
        except Exception as e:
            return {"source":"error","error":str(e)}
    else:
        return {"source":"no-ipfs"}

def save_locally(encrypted_bytes):
    fname = f"encrypted_{int(time.time())}.bin"
    with open(fname,"wb") as fh: fh.write(encrypted_bytes)
    return {"source":"local","path":fname}
