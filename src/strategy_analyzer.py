"""交易策略分析模块 - 识别机器人交易模式"""
from typing import List, Dict, Set
from collections import Counter, defaultdict
from datetime import datetime
from src.config import (
    SNIPER_TIME_THRESHOLD,
    SANDWICH_BLOCK_RANGE,
    ARBITRAGE_TIME_THRESHOLD,
    HIGH_FREQUENCY_TRADES
)


class StrategyAnalyzer:
    """分析交易策略，识别机器人行为模式"""

    def __init__(self, bsc_client, dex_parser):
        self.client = bsc_client
        self.parser = dex_parser

    def analyze_strategy(self, trades: List[Dict]) -> Dict:
        """综合分析交易策略"""
        if not trades:
            return {'strategy_type': 'UNKNOWN', 'confidence': 0, 'features': {}}

        # 各项特征分析
        features = {
            'timing_analysis': self._analyze_timing_patterns(trades),
            'token_selection': self._analyze_token_selection(trades),
            'position_management': self._analyze_position_management(trades),
            'execution_speed': self._analyze_execution_speed(trades),
            'behavior_patterns': self._analyze_behavior_patterns(trades),
        }

        # 策略识别
        strategy_scores = self._identify_strategies(trades, features)

        # 确定主要策略
        primary_strategy = max(strategy_scores.items(), key=lambda x: x[1])

        return {
            'strategy_type': primary_strategy[0],
            'confidence': primary_strategy[1],
            'strategy_scores': strategy_scores,
            'features': features,
            'recommendations': self._generate_recommendations(primary_strategy[0], features)
        }

    def _analyze_timing_patterns(self, trades: List[Dict]) -> Dict:
        """分析交易时间模式"""
        timestamps = [t['timestamp'] for t in trades]

        # 交易时段分布（24小时）
        hours = [datetime.fromtimestamp(ts).hour for ts in timestamps]
        hour_distribution = Counter(hours)

        # 交易频率
        if len(timestamps) > 1:
            time_diffs = [timestamps[i+1] - timestamps[i] for i in range(len(timestamps)-1)]
            avg_interval = sum(time_diffs) / len(time_diffs)
            min_interval = min(time_diffs)
        else:
            avg_interval = 0
            min_interval = 0

        # 检测高频交易
        trades_per_hour = defaultdict(int)
        for ts in timestamps:
            hour_key = ts // 3600
            trades_per_hour[hour_key] += 1

        max_trades_per_hour = max(trades_per_hour.values()) if trades_per_hour else 0
        is_high_frequency = max_trades_per_hour >= HIGH_FREQUENCY_TRADES

        return {
            'hour_distribution': dict(hour_distribution),
            'most_active_hours': hour_distribution.most_common(3),
            'avg_interval_seconds': avg_interval,
            'min_interval_seconds': min_interval,
            'max_trades_per_hour': max_trades_per_hour,
            'is_high_frequency': is_high_frequency,
        }

    def _analyze_token_selection(self, trades: List[Dict]) -> Dict:
        """分析代币选择偏好"""
        # 统计交易的代币
        traded_tokens = set()
        for trade in trades:
            token = trade['token_out'] if trade['type'] == 'BUY' else trade['token_in']
            traded_tokens.add(token)

        # 代币多样性
        unique_tokens = len(traded_tokens)

        # 检测是否专注于某些代币
        token_trade_count = Counter()
        for trade in trades:
            token = trade['token_out'] if trade['type'] == 'BUY' else trade['token_in']
            token_trade_count[token] += 1

        # 最常交易的代币
        top_tokens = token_trade_count.most_common(5)

        # 集中度分析
        if token_trade_count:
            top_token_ratio = token_trade_count.most_common(1)[0][1] / len(trades)
        else:
            top_token_ratio = 0

        return {
            'unique_tokens': unique_tokens,
            'total_trades': len(trades),
            'top_tokens': top_tokens,
            'top_token_concentration': top_token_ratio,
            'is_diversified': unique_tokens > 10,
            'is_focused': unique_tokens <= 3,
        }

    def _analyze_position_management(self, trades: List[Dict]) -> Dict:
        """分析仓位管理"""
        buy_trades = [t for t in trades if t['type'] == 'BUY']
        sell_trades = [t for t in trades if t['type'] == 'SELL']

        # 买卖比例
        buy_sell_ratio = len(buy_trades) / len(sell_trades) if sell_trades else float('inf')

        # 平均交易规模（以BNB计）
        buy_amounts = [t['amount_in'] / 1e18 for t in buy_trades]
        sell_amounts = [t['amount_out'] / 1e18 for t in sell_trades]

        avg_buy_size = sum(buy_amounts) / len(buy_amounts) if buy_amounts else 0
        avg_sell_size = sum(sell_amounts) / len(sell_amounts) if sell_amounts else 0

        # 交易规模一致性
        if len(buy_amounts) > 1:
            buy_size_variance = sum((x - avg_buy_size) ** 2 for x in buy_amounts) / len(buy_amounts)
            is_consistent_sizing = buy_size_variance < (avg_buy_size * 0.5) ** 2
        else:
            is_consistent_sizing = False

        return {
            'buy_count': len(buy_trades),
            'sell_count': len(sell_trades),
            'buy_sell_ratio': buy_sell_ratio,
            'avg_buy_size_bnb': avg_buy_size,
            'avg_sell_size_bnb': avg_sell_size,
            'is_consistent_sizing': is_consistent_sizing,
        }

    def _analyze_execution_speed(self, trades: List[Dict]) -> Dict:
        """分析执行速度（判断是否为抢跑机器人）"""
        # 分析买入后多快卖出
        token_trades = defaultdict(lambda: {'buys': [], 'sells': []})

        for trade in trades:
            token = trade['token_out'] if trade['type'] == 'BUY' else trade['token_in']
            if trade['type'] == 'BUY':
                token_trades[token]['buys'].append(trade)
            else:
                token_trades[token]['sells'].append(trade)

        holding_times = []
        for token, ts in token_trades.items():
            buys = sorted(ts['buys'], key=lambda x: x['timestamp'])
            sells = sorted(ts['sells'], key=lambda x: x['timestamp'])

            for i, buy in enumerate(buys):
                if i < len(sells):
                    sell = sells[i]
                    holding_time = sell['timestamp'] - buy['timestamp']
                    holding_times.append(holding_time)

        avg_holding_time = sum(holding_times) / len(holding_times) if holding_times else 0
        min_holding_time = min(holding_times) if holding_times else 0

        # 判断是否为超短线
        is_ultra_short_term = avg_holding_time < 300  # 5分钟以内

        return {
            'avg_holding_seconds': avg_holding_time,
            'min_holding_seconds': min_holding_time,
            'is_ultra_short_term': is_ultra_short_term,
        }

    def _analyze_behavior_patterns(self, trades: List[Dict]) -> Dict:
        """分析行为模式"""
        patterns = {
            'sniper_signals': 0,
            'sandwich_signals': 0,
            'arbitrage_signals': 0,
            'grid_signals': 0,
        }

        # 检测狙击行为：快速买入新币
        for trade in trades:
            if trade['type'] == 'BUY':
                token = trade['token_out']
                # 这里可以进一步检查代币创建时间
                # creation_block = self.parser.get_token_creation_block(token)
                # if creation_block and (trade['block'] - creation_block) < 100:
                #     patterns['sniper_signals'] += 1
                pass

        # 检测夹子攻击：区块接近的同一代币买卖
        trades_by_token = defaultdict(list)
        for trade in trades:
            token = trade['token_out'] if trade['type'] == 'BUY' else trade['token_in']
            trades_by_token[token].append(trade)

        for token, token_trades in trades_by_token.items():
            sorted_trades = sorted(token_trades, key=lambda x: x['block'])
            for i in range(len(sorted_trades) - 1):
                if sorted_trades[i+1]['block'] - sorted_trades[i]['block'] <= SANDWICH_BLOCK_RANGE:
                    patterns['sandwich_signals'] += 1

        # 检测套利：快速买卖同一代币
        for token, token_trades in trades_by_token.items():
            sorted_trades = sorted(token_trades, key=lambda x: x['timestamp'])
            for i in range(len(sorted_trades) - 1):
                t1, t2 = sorted_trades[i], sorted_trades[i+1]
                if t1['type'] != t2['type'] and (t2['timestamp'] - t1['timestamp']) < ARBITRAGE_TIME_THRESHOLD:
                    patterns['arbitrage_signals'] += 1

        # 检测网格交易：多次重复买卖同一代币
        for token, token_trades in trades_by_token.items():
            if len(token_trades) >= 6:  # 至少3买3卖
                buy_count = sum(1 for t in token_trades if t['type'] == 'BUY')
                sell_count = sum(1 for t in token_trades if t['type'] == 'SELL')
                if abs(buy_count - sell_count) <= 1:  # 买卖次数接近
                    patterns['grid_signals'] += 1

        return patterns

    def _identify_strategies(self, trades: List[Dict], features: Dict) -> Dict[str, float]:
        """识别策略类型并打分（0-1）"""
        scores = {
            'TOKEN_SNIPER': 0.0,      # 新币狙击
            'SANDWICH_BOT': 0.0,      # 夹子机器人
            'ARBITRAGE_BOT': 0.0,     # 套利机器人
            'MOMENTUM_TRADER': 0.0,   # 趋势跟踪
            'GRID_TRADER': 0.0,       # 网格交易
            'SCALPER': 0.0,           # 超短线剥头皮
            'SWING_TRADER': 0.0,      # 波段交易
        }

        timing = features['timing_analysis']
        tokens = features['token_selection']
        positions = features['position_management']
        speed = features['execution_speed']
        patterns = features['behavior_patterns']

        # TOKEN_SNIPER 特征
        if timing['is_high_frequency'] and tokens['is_diversified']:
            scores['TOKEN_SNIPER'] += 0.5
        if patterns['sniper_signals'] > 0:
            scores['TOKEN_SNIPER'] += 0.3

        # SANDWICH_BOT 特征
        if patterns['sandwich_signals'] > 0:
            scores['SANDWICH_BOT'] += 0.6
        if timing['min_interval_seconds'] < 30:
            scores['SANDWICH_BOT'] += 0.2

        # ARBITRAGE_BOT 特征
        if patterns['arbitrage_signals'] > len(trades) * 0.2:
            scores['ARBITRAGE_BOT'] += 0.5
        if speed['is_ultra_short_term']:
            scores['ARBITRAGE_BOT'] += 0.3

        # GRID_TRADER 特征
        if patterns['grid_signals'] > 0:
            scores['GRID_TRADER'] += 0.5
        if positions['is_consistent_sizing'] and tokens['is_focused']:
            scores['GRID_TRADER'] += 0.3

        # SCALPER 特征
        if speed['is_ultra_short_term'] and timing['is_high_frequency']:
            scores['SCALPER'] += 0.6

        # MOMENTUM_TRADER 特征
        if not timing['is_high_frequency'] and positions['buy_sell_ratio'] > 0.8:
            scores['MOMENTUM_TRADER'] += 0.4

        # SWING_TRADER 特征
        if speed['avg_holding_seconds'] > 3600 * 24:  # 持仓超过1天
            scores['SWING_TRADER'] += 0.5

        return scores

    def _generate_recommendations(self, strategy: str, features: Dict) -> List[str]:
        """根据识别的策略生成建议"""
        recommendations = []

        if strategy == 'TOKEN_SNIPER':
            recommendations.append("该钱包是新币狙击机器人")
            recommendations.append("关注新币上线时间，使用区块监听")
            recommendations.append("需要极快的执行速度和抢跑能力")
            recommendations.append("建议：监控流动性添加事件，使用Flashbots防夹")

        elif strategy == 'SANDWICH_BOT':
            recommendations.append("该钱包使用夹子攻击策略")
            recommendations.append("在大额交易前后进行买卖以获利")
            recommendations.append("需要mempool监控和快速执行")
            recommendations.append("注意：此策略可能违反某些平台规则")

        elif strategy == 'ARBITRAGE_BOT':
            recommendations.append("该钱包是套利机器人")
            recommendations.append("在不同DEX之间进行价格套利")
            recommendations.append("需要实时监控多个DEX价格")
            recommendations.append("建议：使用闪电贷放大收益")

        elif strategy == 'GRID_TRADER':
            recommendations.append("该钱包使用网格交易策略")
            recommendations.append("在特定价格区间反复买卖")
            recommendations.append("适合震荡市场")
            recommendations.append("建议：设置合理的网格间距和止损")

        elif strategy == 'SCALPER':
            recommendations.append("该钱包是超短线剥头皮交易者")
            recommendations.append("频繁进出，赚取小额价差")
            recommendations.append("需要极低的交易成本")
            recommendations.append("建议：优化gas费用，选择高流动性代币")

        elif strategy == 'MOMENTUM_TRADER':
            recommendations.append("该钱包使用趋势跟踪策略")
            recommendations.append("跟随市场趋势方向交易")
            recommendations.append("可能使用技术指标判断入场点")

        else:
            recommendations.append("该钱包是波段交易者")
            recommendations.append("持仓时间较长，关注中期趋势")

        return recommendations
