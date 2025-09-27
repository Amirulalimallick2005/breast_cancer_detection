import json, os
from solcx import install_solc, compile_standard
from web3 import Web3
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Read provider and private key from environment variables
PROVIDER = os.getenv("PROVIDER_URL", "http://127.0.0.1:7545")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")  # ✅ Correct key name

# Paths
CONTRACT_PATH = os.path.join(os.path.dirname(__file__), "predictionRegistry.sol")
BUILD_DIR = os.path.join(os.path.dirname(__file__), "build")

def compile_contract(solc_version="0.8.0"):

    install_solc(solc_version)

    with open(CONTRACT_PATH, "r") as fh:
        source = fh.read()

    compiled = compile_standard({
        "language": "Solidity",
        "sources": {"PredictionRegistry.sol": {"content": source}},
        "settings": {"outputSelection": {"*": {"*": ["abi","evm.bytecode"]}}}
    }, solc_version=solc_version)

    abi = compiled["contracts"]["PredictionRegistry.sol"]["PredictionRegistry"]["abi"]
    bytecode = compiled["contracts"]["PredictionRegistry.sol"]["PredictionRegistry"]["evm"]["bytecode"]["object"]

    os.makedirs(BUILD_DIR, exist_ok=True)
    with open(os.path.join(BUILD_DIR,"abi.json"),"w") as f:
        json.dump(abi,f)
    with open(os.path.join(BUILD_DIR,"bytecode.txt"),"w") as f:
        f.write(bytecode)

    return abi, bytecode

def deploy():
    abi, bytecode = compile_contract()
    w3 = Web3(Web3.HTTPProvider(PROVIDER))
    assert w3.is_connected(), "❌ Provider not connected"

    if not PRIVATE_KEY:
        raise Exception("❌ PRIVATE_KEY not found. Set it in .env file.")

    acct = w3.eth.account.from_key(PRIVATE_KEY)

    Contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    txn = Contract.constructor().build_transaction({
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address),
        "gas": 3000000,
        "gasPrice": w3.to_wei("1","gwei")
    })
    signed = acct.sign_transaction(txn)
    txh = w3.eth.send_raw_transaction(signed.raw_transaction)
    rcpt = w3.eth.wait_for_transaction_receipt(txh)
    address = rcpt.contractAddress

    with open(os.path.join(BUILD_DIR, "contract_address.json"), "w") as f:
        json.dump({"address": address}, f)

    print("✅ Deployed at:", address)

if __name__ == "__main__":
    deploy()
