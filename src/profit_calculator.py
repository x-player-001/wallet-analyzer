"""盈亏计算模块"""
from typing import List, Dict, Tuple
from collections import defaultdict
from datetime import datetime


class ProfitCalculator:
    """计算交易盈亏和统计数据"""

    def __init__(self):
        self.trades = []
        self.positions = defaultdict(list)  # token -> [买入记录]

    def calculate_pnl(self, trades: List[Dict]) -> Dict:
        """计算整体盈亏情况"""
        self.trades = sorted(trades, key=lambda x: x['timestamp'])
        self._match_trades()

        # 统计数据
        total_trades = len(self.trades)
        buy_trades = [t for t in self.trades if t['type'] == 'BUY']
        sell_trades = [t for t in self.trades if t['type'] == 'SELL']

        # 计算已完成的交易对
        completed_trades = self._get_completed_trades()

        # 盈利/亏损统计
        profitable_trades = [t for t in completed_trades if t['pnl'] > 0]
        losing_trades = [t for t in completed_trades if t['pnl'] < 0]

        win_rate = len(profitable_trades) / len(completed_trades) if completed_trades else 0

        total_profit = sum(t['pnl'] for t in profitable_trades)
        total_loss = abs(sum(t['pnl'] for t in losing_trades))

        avg_profit = total_profit / len(profitable_trades) if profitable_trades else 0
        avg_loss = total_loss / len(losing_trades) if losing_trades else 0

        profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')

        # 持仓时间分析
        holding_times = [t['holding_time'] for t in completed_trades]
        avg_holding_time = sum(holding_times) / len(holding_times) if holding_times else 0

        return {
            'total_trades': total_trades,
            'buy_trades': len(buy_trades),
            'sell_trades': len(sell_trades),
            'completed_trades': len(completed_trades),
            'win_rate': win_rate,
            'profitable_trades': len(profitable_trades),
            'losing_trades': len(losing_trades),
            'total_profit_bnb': total_profit,
            'total_loss_bnb': total_loss,
            'net_profit_bnb': total_profit - total_loss,
            'avg_profit_bnb': avg_profit,
            'avg_loss_bnb': avg_loss,
            'profit_factor': profit_factor,
            'avg_holding_time_hours': avg_holding_time / 3600,
            'completed_trade_details': completed_trades,
        }

    def _match_trades(self):
        """匹配买入和卖出交易"""
        for trade in self.trades:
            token = trade['token_out'] if trade['type'] == 'BUY' else trade['token_in']

            if trade['type'] == 'BUY':
                # 记录买入
                self.positions[token].append({
                    'buy_price_bnb': trade['amount_in'] / 1e18,  # 假设用BNB买入
                    'amount': trade['amount_out'],
                    'timestamp': trade['timestamp'],
                    'hash': trade['hash'],
                    'gas_fee': trade['gas_fee_bnb']
                })
            else:
                # 卖出时匹配买入记录（FIFO）
                if token in self.positions and self.positions[token]:
                    # 这里简化处理，实际应该按数量匹配
                    pass

    def _get_completed_trades(self) -> List[Dict]:
        """获取已完成的交易对（有买有卖）"""
        completed = []

        # 按代币分组
        token_trades = defaultdict(lambda: {'buys': [], 'sells': []})

        for trade in self.trades:
            token = trade['token_out'] if trade['type'] == 'BUY' else trade['token_in']

            if trade['type'] == 'BUY':
                token_trades[token]['buys'].append(trade)
            else:
                token_trades[token]['sells'].append(trade)

        # 匹配买卖对（FIFO）
        for token, trades in token_trades.items():
            buys = sorted(trades['buys'], key=lambda x: x['timestamp'])
            sells = sorted(trades['sells'], key=lambda x: x['timestamp'])

            for i, buy in enumerate(buys):
                if i < len(sells):
                    sell = sells[i]

                    # 计算盈亏（简化计算）
                    buy_value_bnb = buy['amount_in'] / 1e18
                    sell_value_bnb = sell['amount_out'] / 1e18
                    pnl = sell_value_bnb - buy_value_bnb - buy['gas_fee_bnb'] - sell['gas_fee_bnb']

                    holding_time = sell['timestamp'] - buy['timestamp']

                    completed.append({
                        'token': token,
                        'buy_hash': buy['hash'],
                        'sell_hash': sell['hash'],
                        'buy_time': buy['timestamp'],
                        'sell_time': sell['timestamp'],
                        'holding_time': holding_time,
                        'buy_value_bnb': buy_value_bnb,
                        'sell_value_bnb': sell_value_bnb,
                        'pnl': pnl,
                        'roi': (pnl / buy_value_bnb * 100) if buy_value_bnb > 0 else 0,
                    })

        return completed

    def get_token_statistics(self, trades: List[Dict]) -> Dict[str, Dict]:
        """按代币统计交易情况"""
        token_stats = defaultdict(lambda: {
            'buy_count': 0,
            'sell_count': 0,
            'total_buy_bnb': 0,
            'total_sell_bnb': 0,
            'first_trade': None,
            'last_trade': None,
        })

        for trade in trades:
            token = trade['token_out'] if trade['type'] == 'BUY' else trade['token_in']

            if trade['type'] == 'BUY':
                token_stats[token]['buy_count'] += 1
                token_stats[token]['total_buy_bnb'] += trade['amount_in'] / 1e18
            else:
                token_stats[token]['sell_count'] += 1
                token_stats[token]['total_sell_bnb'] += trade['amount_out'] / 1e18

            # 记录首次和最后交易时间
            if not token_stats[token]['first_trade']:
                token_stats[token]['first_trade'] = trade['timestamp']
            token_stats[token]['last_trade'] = trade['timestamp']

        return dict(token_stats)

    @staticmethod
    def format_timestamp(timestamp: int) -> str:
        """格式化时间戳"""
        return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

    @staticmethod
    def format_duration(seconds: int) -> str:
        """格式化时间间隔"""
        if seconds < 60:
            return f"{seconds}秒"
        elif seconds < 3600:
            return f"{seconds // 60}分钟"
        elif seconds < 86400:
            return f"{seconds // 3600}小时"
        else:
            return f"{seconds // 86400}天"
