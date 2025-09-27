import json, os
from web3 import Web3

def get_web3():
    provider = os.getenv("PROVIDER_URL", "http://127.0.0.1:7545")
    return Web3(Web3.HTTPProvider(provider))

def load_contract(w3: Web3):
    build_dir = os.path.join("blockchain","build")
    with open(os.path.join(build_dir,"abi.json")) as f: abi = json.load(f)
    with open(os.path.join(build_dir,"contract_address.json")) as f: addr = json.load(f)["address"]
    return w3.eth.contract(address=addr, abi=abi)

def add_record_onchain(patient_hash_hex: str, record_hash_hex: str, uri: str, model_version: str):
    w3 = get_web3()
    assert w3.is_connected(), "Provider not connected"

    contract = load_contract(w3)

    pk = os.getenv("PRIVATE_KEY")  # Ganache private key
    acct = w3.eth.account.from_key(pk)

    # Convert hex strings to bytes32
    patient_hash_bytes32 = bytes.fromhex(patient_hash_hex[2:]) if patient_hash_hex.startswith("0x") else bytes.fromhex(patient_hash_hex)
    record_hash_bytes32  = bytes.fromhex(record_hash_hex[2:])  if record_hash_hex.startswith("0x")  else bytes.fromhex(record_hash_hex)

    txn = contract.functions.addRecord(
        patient_hash_bytes32, record_hash_bytes32, uri, model_version
    ).build_transaction({
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address),
        "gas": 300000,
        "gasPrice": w3.to_wei("1","gwei")
    })
    signed = acct.sign_transaction(txn)
    txh = w3.eth.send_raw_transaction(signed.raw_transaction)
    rcpt = w3.eth.wait_for_transaction_receipt(txh)
    return txh.hex(), rcpt
