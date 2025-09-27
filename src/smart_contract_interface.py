"""
High-level functions to add and query records in the deployed contract.
"""

from web3 import Web3
from src.blockchain import get_web3, load_contract
from dotenv import load_dotenv
import os
load_dotenv()
PRIVATE_KEY = os.getenv("PRIVATE_KEY")

def add_record_onchain(record_hash_hex, cid, model_version):
    """
    record_hash_hex: hex string (64 chars) of sha256 of encrypted bytes
    cid: IPFS cid or path as string
    model_version: string
    """
    w3 = get_web3()
    acct = w3.eth.account.from_key(PRIVATE_KEY)
    contract = load_contract(w3)
    # convert hex -> bytes
    record_bytes = w3.toBytes(hexstr=record_hash_hex)
    tx = contract.functions.addRecord(record_bytes, cid, model_version).buildTransaction({
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address),
        "gas": 300000,
        "gasPrice": w3.toWei("1", "gwei")
    })
    signed = acct.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    return receipt

def get_record_by_hash(record_hash_hex):
    w3 = get_web3()
    contract = load_contract(w3)
    record_bytes = w3.toBytes(hexstr=record_hash_hex)
    return contract.functions.getRecordByHash(record_bytes).call()
