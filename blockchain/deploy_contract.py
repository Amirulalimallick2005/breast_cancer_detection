"""
Deploy compiled contract to local Ganache or a provider set in .env.
Writes contract address to blockchain/build/contract_address.json
"""

import json, os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()
PROVIDER_URL = os.getenv("PROVIDER_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
BUILD_DIR = "blockchain/build"

def deploy():
    # Read compiled outputs
    with open(os.path.join(BUILD_DIR, "abi.json"), "r") as fh:
        abi = json.load(fh)
    with open(os.path.join(BUILD_DIR, "bytecode.txt"), "r") as fh:
        bytecode = fh.read().strip()

    w3 = Web3(Web3.HTTPProvider(PROVIDER_URL))
    assert w3.is_connected(), "Web3 provider not connected. Start Ganache or set PROVIDER_URL."

    acct = w3.eth.account.from_key(PRIVATE_KEY)
    Contract = w3.eth.contract(abi=abi, bytecode=bytecode)

    construct_txn = Contract.constructor().buildTransaction({
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address),
        "gas": 3000000,
        "gasPrice": w3.toWei("1", "gwei")
    })
    signed = acct.sign_transaction(construct_txn)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    address = receipt.contractAddress
    os.makedirs(BUILD_DIR, exist_ok=True)
    with open(os.path.join(BUILD_DIR, "contract_address.json"), "w") as fh:
        json.dump({"address": address}, fh)

    print("Contract deployed at:", address)
    return address, abi

if __name__ == "__main__":
    deploy()
