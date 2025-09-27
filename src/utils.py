"""
Small helper utilities: hashing, generating patient-hash (salted), encryption and IPFS.
"""

import hashlib, json, time, os
from cryptography.fernet import Fernet
from dotenv import load_dotenv
load_dotenv()
PATIENT_SALT = os.getenv("PATIENT_SALT", "default_salt_change_me")

# IPFS thin helper (optional)
try:
    import ipfshttpclient
    IPFS_AVAILABLE = True
except Exception:
    IPFS_AVAILABLE = False

def patient_hash(patient_id):
    """
    Returns hex string SHA256(patient_id + salt)
    """
    hs = hashlib.sha256((str(patient_id) + PATIENT_SALT).encode()).hexdigest()
    return hs

def generate_fernet_key():
    return Fernet.generate_key()

def encrypt_record(obj, key):
    """
    obj: serializable python object
    key: fernet key bytes
    returns encrypted bytes
    """
    f = Fernet(key)
    data = json.dumps(obj).encode()
    token = f.encrypt(data)
    return token

def decrypt_record(token, key):
    f = Fernet(key)
    return json.loads(f.decrypt(token).decode())

def save_to_ipfs_or_local(encrypted_bytes):
    """
    Tries IPFS then falls back to saving locally.
    Returns dict with metadata (source, cid/path).
    """
    if IPFS_AVAILABLE:
        try:
            client = ipfshttpclient.connect()
            cid = client.add_bytes(encrypted_bytes)
            return {"source": "ipfs", "cid": cid}
        except Exception as e:
            # fall back
            pass
    # fallback local storage
    fname = f"encrypted_record_{int(time.time())}.bin"
    with open(fname, "wb") as fh:
        fh.write(encrypted_bytes)
    return {"source": "local", "path": fname}

def sha256_hex(b: bytes):
    return hashlib.sha256(b).hexdigest()
