# verify.py
import hashlib
from utils.offchain import sha256_hex
from blockchain.interact import get_record_by_hash
from utils.offchain import save_locally

# Suppose you have record_hash_hex (64 hex chars)
enc_hex = None # load encrypted bytes from IPFS or local path
# If saved locally, read file into bytes: enc = open(path,'rb').read()
# Compute hex:
hex_local = hashlib.sha256(enc).hexdigest()
# Compare hex_local == onchain_hex

# To fetch onchain:
record_hash_bytes = bytes.fromhex(onchain_hex)  # if you stored hex
rec = get_record_by_hash(record_hash_bytes)
# rec returns (bytes32, cid, modelVersion, submitter, timestamp)
cid = rec[1]
# if cid is local path, read and decrypt with encryption key (provided to authorized auditor)
