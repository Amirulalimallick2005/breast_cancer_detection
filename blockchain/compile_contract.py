"""
Compile the Solidity contract using py-solc-x.
Saves ABI and bytecode under blockchain/build/.
"""

import json, os
from solcx import install_solc, compile_standard

CONTRACT_PATH = "blockchain/BreastCancerDetection.sol"
BUILD_DIR = "blockchain/build"

def compile_contract(solc_version="0.8.10"):
    install_solc(solc_version)
    with open(CONTRACT_PATH, "r") as f:
        source = f.read()

    compiled = compile_standard({
        "language": "Solidity",
        "sources": {"BreastCancerDetection.sol": {"content": source}},
        "settings": {
            "outputSelection": {
                "*": {"*": ["abi", "evm.bytecode"]}
            }
        }
    }, solc_version=solc_version)

    abi = compiled["contracts"]["BreastCancerDetection.sol"]["BreastCancerDetection"]["abi"]
    bytecode = compiled["contracts"]["BreastCancerDetection.sol"]["BreastCancerDetection"]["evm"]["bytecode"]["object"]

    os.makedirs(BUILD_DIR, exist_ok=True)
    with open(os.path.join(BUILD_DIR, "abi.json"), "w") as fh:
        json.dump(abi, fh)
    with open(os.path.join(BUILD_DIR, "bytecode.txt"), "w") as fh:
        fh.write(bytecode)

    print("Compiled contract. ABI and bytecode saved in", BUILD_DIR)
    return abi, bytecode

if __name__ == "__main__":
    compile_contract()
