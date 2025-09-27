import os, json, base64, hashlib, time
from Crypto.Cipher import AES  # pip install pycryptodome

def generate_key() -> bytes:
    return os.urandom(32)  # 256-bit

def encrypt_json(payload: dict, key: bytes) -> dict:
    # AES-GCM
    data = json.dumps(payload, separators=(",",":")).encode("utf-8")
    nonce = os.urandom(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    return {
        "nonce": base64.b64encode(nonce).decode(),
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "tag": base64.b64encode(tag).decode(),
        "alg": "AES-256-GCM"
    }

def save_local(encrypted_obj: dict, folder="encrypted") -> str:
    os.makedirs(folder, exist_ok=True)
    fname = f"record_{int(time.time())}.json"
    path = os.path.join(folder, fname)
    with open(path, "w") as f: json.dump(encrypted_obj, f)
    return path  # return a local URI path

def hash_ciphertext(encrypted_obj: dict) -> bytes:
    # Hash ciphertext bytes (keccak or sha256). For Ethereum, keccak is common.
    raw = base64.b64decode(encrypted_obj["ciphertext"].encode())
    try:
        from eth_hash.auto import keccak  # pip install eth-hash
        return keccak(raw)
    except Exception:
        return hashlib.sha256(raw).digest()  # fallback
