# blockchain/interact.py
import json, os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()
PROVIDER = os.getenv("PROVIDER_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
BUILD_DIR = "blockchain/build"

def _load_contract(w3):
    with open(os.path.join(BUILD_DIR, "abi.json"), "r") as f:
        abi = json.load(f)
    addr = json.load(open(os.path.join(BUILD_DIR, "contract_address.json")))["address"]
    return w3.eth.contract(address=addr, abi=abi)

def add_record_onchain(record_hash_bytes: bytes, cid: str, model_version: str):
    """
    record_hash_bytes: exact 32-byte digest (hashlib.sha256(...).digest())
    cid: IPFS CID or path
    model_version: string
    """
    w3 = Web3(Web3.HTTPProvider(PROVIDER))
    assert w3.is_connected(), "provider not connected"
    acct = w3.eth.account.from_key(PRIVATE_KEY)
    contract = _load_contract(w3)
    txn = contract.functions.addRecord(record_hash_bytes, cid, model_version).buildTransaction({
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address),
        "gas": 300000,
        "gasPrice": w3.toWei("1","gwei")
    })
    signed = acct.sign_transaction(txn)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    return receipt

def get_record_by_hash(record_hash_bytes: bytes):
    w3 = Web3(Web3.HTTPProvider(PROVIDER))
    contract = _load_contract(w3)
    return contract.functions.getRecordByHash(record_hash_bytes).call()
