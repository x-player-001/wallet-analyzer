"""BSC区块链客户端"""
import time
import requests
from web3 import Web3
from typing import List, Dict, Optional
from src.config import BSC_RPC_URL, BSCSCAN_API_KEY, BSCSCAN_API_URL


class BSCClient:
    """BSC链交互客户端"""

    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(BSC_RPC_URL))
        self.api_key = BSCSCAN_API_KEY

        if not self.w3.is_connected():
            raise ConnectionError("无法连接到BSC节点")

    def get_normal_transactions(self, address: str, start_block: int = 0, end_block: int = 99999999) -> List[Dict]:
        """获取普通交易记录"""
        params = {
            'module': 'account',
            'action': 'txlist',
            'address': address,
            'startblock': start_block,
            'endblock': end_block,
            'sort': 'desc',
            'apikey': self.api_key
        }

        return self._call_bscscan_api(params)

    def get_internal_transactions(self, address: str, start_block: int = 0, end_block: int = 99999999) -> List[Dict]:
        """获取内部交易记录"""
        params = {
            'module': 'account',
            'action': 'txlistinternal',
            'address': address,
            'startblock': start_block,
            'endblock': end_block,
            'sort': 'desc',
            'apikey': self.api_key
        }

        return self._call_bscscan_api(params)

    def get_token_transfers(self, address: str, start_block: int = 0, end_block: int = 99999999) -> List[Dict]:
        """获取BEP20代币转账记录"""
        params = {
            'module': 'account',
            'action': 'tokentx',
            'address': address,
            'startblock': start_block,
            'endblock': end_block,
            'sort': 'desc',
            'apikey': self.api_key
        }

        return self._call_bscscan_api(params)

    def get_transaction_receipt(self, tx_hash: str) -> Optional[Dict]:
        """获取交易收据"""
        try:
            receipt = self.w3.eth.get_transaction_receipt(tx_hash)
            return dict(receipt)
        except Exception as e:
            print(f"获取交易收据失败 {tx_hash}: {e}")
            return None

    def get_transaction(self, tx_hash: str) -> Optional[Dict]:
        """获取交易详情"""
        try:
            tx = self.w3.eth.get_transaction(tx_hash)
            return dict(tx)
        except Exception as e:
            print(f"获取交易详情失败 {tx_hash}: {e}")
            return None

    def get_block_by_number(self, block_number: int) -> Optional[Dict]:
        """获取区块信息"""
        try:
            block = self.w3.eth.get_block(block_number)
            return dict(block)
        except Exception as e:
            print(f"获取区块信息失败 {block_number}: {e}")
            return None

    def get_current_block(self) -> int:
        """获取当前区块高度"""
        return self.w3.eth.block_number

    def _call_bscscan_api(self, params: Dict) -> List[Dict]:
        """调用BscScan API"""
        try:
            response = requests.get(BSCSCAN_API_URL, params=params, timeout=30)
            data = response.json()

            if data['status'] == '1' and data['message'] == 'OK':
                return data['result']
            elif data['message'] == 'No transactions found':
                return []
            else:
                print(f"BscScan API错误: {data.get('message', 'Unknown error')}")
                return []

        except Exception as e:
            print(f"调用BscScan API失败: {e}")
            return []

        # API限流保护
        time.sleep(0.2)

    def get_token_info(self, token_address: str) -> Optional[Dict]:
        """获取代币基本信息"""
        try:
            # ERC20标准ABI（精简版）
            erc20_abi = [
                {
                    "constant": True,
                    "inputs": [],
                    "name": "name",
                    "outputs": [{"name": "", "type": "string"}],
                    "type": "function"
                },
                {
                    "constant": True,
                    "inputs": [],
                    "name": "symbol",
                    "outputs": [{"name": "", "type": "string"}],
                    "type": "function"
                },
                {
                    "constant": True,
                    "inputs": [],
                    "name": "decimals",
                    "outputs": [{"name": "", "type": "uint8"}],
                    "type": "function"
                }
            ]

            contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(token_address),
                abi=erc20_abi
            )

            return {
                'address': token_address,
                'name': contract.functions.name().call(),
                'symbol': contract.functions.symbol().call(),
                'decimals': contract.functions.decimals().call()
            }
        except Exception as e:
            print(f"获取代币信息失败 {token_address}: {e}")
            return {
                'address': token_address,
                'name': 'Unknown',
                'symbol': 'UNKNOWN',
                'decimals': 18
            }
