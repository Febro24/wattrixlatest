from django.test import TestCase
from web3 import Web3, HTTPProvider
from django.conf import settings

class BlockchainConnectionTest(TestCase):
    def test_block_number(self):
        url = "https://polygon-amoy.drpc.org"  # url string
        
        web3 = Web3(HTTPProvider(url))
        if web3.is_connected():
            print(f"Successfully connected to {url}")
            print(f"Current block number: {web3.eth.block_number}")
        else:
            print(f"Failed to connect to {url}")
        
        self.assertTrue(web3.is_connected(), "Should be connected to blockchain provider")
