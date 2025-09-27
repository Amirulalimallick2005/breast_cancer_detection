import hashlib
import json
from datetime import datetime
from web3 import Web3
import os
from dotenv import load_dotenv

load_dotenv()

# -----------------------
# Blockchain Data Classes
# -----------------------

class Block:
    def __init__(self, index, previous_hash, timestamp, data):
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.data = data
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        return hashlib.sha256(
            json.dumps({
                "index": self.index,
                "previous_hash": self.previous_hash,
                "timestamp": self.timestamp,
                "data": self.data
            }, sort_keys=True).encode()
        ).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, "0", str(datetime.now()), "Genesis Block")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        latest_block = self.get_latest_block()
        new_block = Block(len(self.chain), latest_block.hash, str(datetime.now()), data)
        self.chain.append(new_block)

# -----------------------
# Web3 Helpers
# -----------------------

from web3 import Web3

def get_web3():
    ganache_url = "http://127.0.0.1:7545"
    web3 = Web3(Web3.HTTPProvider(ganache_url))
    if not web3.is_connected():
        raise ConnectionError("Unable to connect to Ganache")
    return web3

def load_contract(web3, contract_address, abi):
    return web3.eth.contract(address=contract_address, abi=abi)

