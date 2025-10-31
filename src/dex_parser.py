"""DEX交易解析器"""
from typing import List, Dict, Optional
from web3 import Web3
from src.config import DEX_ROUTERS, WBNB_ADDRESS


class DEXParser:
    """DEX交易解析器，支持PancakeSwap等主流DEX"""

    # Swap事件签名
    SWAP_EVENT_SIGNATURE = Web3.keccak(text="Swap(address,uint256,uint256,uint256,uint256,address)").hex()

    # Transfer事件签名
    TRANSFER_EVENT_SIGNATURE = Web3.keccak(text="Transfer(address,address,uint256)").hex()

    def __init__(self, bsc_client):
        self.client = bsc_client
        self.dex_routers = {addr.lower(): name for name, addr in DEX_ROUTERS.items()}

    def parse_wallet_transactions(self, address: str) -> List[Dict]:
        """解析钱包的所有DEX交易"""
        print(f"\n正在获取钱包 {address} 的交易记录...")

        # 获取所有交易
        normal_txs = self.client.get_normal_transactions(address)
        token_transfers = self.client.get_token_transfers(address)

        print(f"找到 {len(normal_txs)} 笔普通交易")
        print(f"找到 {len(token_transfers)} 笔代币转账")

        # 解析DEX交易
        dex_trades = []
        processed_hashes = set()

        for tx in normal_txs:
            tx_hash = tx['hash']

            # 避免重复处理
            if tx_hash in processed_hashes:
                continue

            # 检查是否是DEX交互
            to_address = tx.get('to', '').lower()
            if to_address not in self.dex_routers:
                continue

            # 解析这笔交易
            trade = self._parse_swap_transaction(tx, address.lower())
            if trade:
                dex_trades.append(trade)
                processed_hashes.add(tx_hash)

        print(f"\n解析出 {len(dex_trades)} 笔DEX交易")
        return sorted(dex_trades, key=lambda x: x['timestamp'])

    def _parse_swap_transaction(self, tx: Dict, wallet_address: str) -> Optional[Dict]:
        """解析单笔swap交易"""
        try:
            tx_hash = tx['hash']
            receipt = self.client.get_transaction_receipt(tx_hash)

            if not receipt or receipt.get('status') != 1:
                return None

            # 获取交易详情
            tx_detail = self.client.get_transaction(tx_hash)
            if not tx_detail:
                return None

            # 解析日志获取代币转账信息
            logs = receipt.get('logs', [])
            transfers = self._parse_transfers_from_logs(logs, wallet_address)

            if not transfers:
                return None

            # 判断交易类型（买入/卖出）
            trade_type, token_in, amount_in, token_out, amount_out = self._determine_trade_direction(
                transfers, wallet_address
            )

            if not trade_type:
                return None

            # 计算gas费用
            gas_used = int(receipt.get('gasUsed', 0))
            gas_price = int(tx.get('gasPrice', 0))
            gas_fee_wei = gas_used * gas_price
            gas_fee_bnb = gas_fee_wei / 1e18

            return {
                'hash': tx_hash,
                'block': int(tx['blockNumber']),
                'timestamp': int(tx['timeStamp']),
                'dex': self.dex_routers.get(tx['to'].lower(), 'Unknown DEX'),
                'type': trade_type,  # 'BUY' or 'SELL'
                'token_in': token_in,
                'amount_in': amount_in,
                'token_out': token_out,
                'amount_out': amount_out,
                'gas_fee_bnb': gas_fee_bnb,
                'from': tx['from'].lower(),
                'to': tx['to'].lower(),
            }

        except Exception as e:
            print(f"解析交易失败 {tx.get('hash', 'unknown')}: {e}")
            return None

    def _parse_transfers_from_logs(self, logs: List, wallet_address: str) -> List[Dict]:
        """从交易日志中解析Transfer事件"""
        transfers = []

        for log in logs:
            topics = log.get('topics', [])

            # 检查是否是Transfer事件
            if not topics or topics[0].hex() != self.TRANSFER_EVENT_SIGNATURE:
                continue

            try:
                # 解析Transfer参数
                token_address = log['address'].lower()
                from_address = '0x' + topics[1].hex()[-40:] if len(topics) > 1 else None
                to_address = '0x' + topics[2].hex()[-40:] if len(topics) > 2 else None

                # 解析金额
                data = log.get('data', '0x')
                if data and data != '0x':
                    amount = int(data, 16)
                else:
                    amount = 0

                transfers.append({
                    'token': token_address,
                    'from': from_address.lower() if from_address else None,
                    'to': to_address.lower() if to_address else None,
                    'amount': amount
                })

            except Exception as e:
                continue

        return transfers

    def _determine_trade_direction(self, transfers: List[Dict], wallet_address: str) -> tuple:
        """判断交易方向（买入/卖出）"""
        tokens_in = []   # 用户转出的代币
        tokens_out = []  # 用户收到的代币

        for transfer in transfers:
            if transfer['from'] == wallet_address:
                tokens_in.append(transfer)
            elif transfer['to'] == wallet_address:
                tokens_out.append(transfer)

        # 需要有进有出才算有效交易
        if not tokens_in or not tokens_out:
            return None, None, None, None, None

        # 取第一个转出和第一个收到的代币
        token_in = tokens_in[0]['token']
        amount_in = tokens_in[0]['amount']
        token_out = tokens_out[0]['token']
        amount_out = tokens_out[0]['amount']

        # 判断是买入还是卖出
        # 如果转出的是WBNB/稳定币，收到的是其他代币，则为买入
        # 如果转出的是其他代币，收到的是WBNB/稳定币，则为卖出
        if token_in.lower() == WBNB_ADDRESS.lower():
            trade_type = 'BUY'
        elif token_out.lower() == WBNB_ADDRESS.lower():
            trade_type = 'SELL'
        else:
            # 默认判断：第一个转出是卖出，第一个收到是买入
            trade_type = 'BUY'  # 可以进一步优化判断逻辑

        return trade_type, token_in, amount_in, token_out, amount_out

    def get_token_creation_block(self, token_address: str) -> Optional[int]:
        """获取代币创建区块（用于判断是否是狙击新币）"""
        try:
            # 获取代币的第一笔交易
            params = {
                'module': 'account',
                'action': 'tokentx',
                'contractaddress': token_address,
                'page': 1,
                'offset': 1,
                'sort': 'asc'
            }

            result = self.client._call_bscscan_api(params)
            if result and len(result) > 0:
                return int(result[0]['blockNumber'])

            return None
        except Exception as e:
            print(f"获取代币创建区块失败: {e}")
            return None
