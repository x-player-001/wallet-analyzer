"""
BSC钱包交易策略分析器 - 主程序
分析链上交易记录，识别自动交易机器人的策略
"""
import sys
import argparse
from colorama import init, Fore, Style
from tabulate import tabulate

from src.bsc_client import BSCClient
from src.dex_parser import DEXParser
from src.profit_calculator import ProfitCalculator
from src.strategy_analyzer import StrategyAnalyzer

# 初始化colorama（Windows颜色支持）
init(autoreset=True)


def print_banner():
    """打印程序标题"""
    banner = """
    ╔═══════════════════════════════════════════════╗
    ║   BSC Wallet Trading Strategy Analyzer       ║
    ║   分析链上交易策略 · 识别机器人行为模式      ║
    ╚═══════════════════════════════════════════════╝
    """
    print(Fore.CYAN + banner)


def print_section(title: str):
    """打印章节标题"""
    print(f"\n{Fore.YELLOW}{'='*60}")
    print(f"{Fore.YELLOW}{title}")
    print(f"{Fore.YELLOW}{'='*60}\n")


def analyze_wallet(wallet_address: str):
    """分析钱包交易策略"""
    try:
        # 1. 初始化客户端
        print(f"{Fore.GREEN}[1/5] 初始化BSC客户端...")
        client = BSCClient()
        print(f"{Fore.GREEN}✓ 成功连接到BSC网络")

        # 2. 解析交易
        print(f"\n{Fore.GREEN}[2/5] 解析DEX交易...")
        parser = DEXParser(client)
        trades = parser.parse_wallet_transactions(wallet_address)

        if not trades:
            print(f"{Fore.RED}✗ 未找到DEX交易记录")
            return

        print(f"{Fore.GREEN}✓ 成功解析 {len(trades)} 笔DEX交易")

        # 3. 计算盈亏
        print(f"\n{Fore.GREEN}[3/5] 计算盈亏统计...")
        calculator = ProfitCalculator()
        pnl_data = calculator.calculate_pnl(trades)
        print(f"{Fore.GREEN}✓ 盈亏计算完成")

        # 4. 策略分析
        print(f"\n{Fore.GREEN}[4/5] 分析交易策略...")
        analyzer = StrategyAnalyzer(client, parser)
        strategy_result = analyzer.analyze_strategy(trades)
        print(f"{Fore.GREEN}✓ 策略分析完成")

        # 5. 输出报告
        print(f"\n{Fore.GREEN}[5/5] 生成分析报告...")
        print_analysis_report(wallet_address, trades, pnl_data, strategy_result)

    except ConnectionError as e:
        print(f"{Fore.RED}✗ 连接错误: {e}")
        print(f"{Fore.YELLOW}提示: 请检查网络连接和RPC节点配置")
    except Exception as e:
        print(f"{Fore.RED}✗ 分析失败: {e}")
        import traceback
        traceback.print_exc()


def print_analysis_report(address: str, trades: list, pnl_data: dict, strategy: dict):
    """打印分析报告"""
    print_section("📊 钱包分析报告")

    # 基本信息
    print(f"{Fore.CYAN}钱包地址: {Fore.WHITE}{address}")
    print(f"{Fore.CYAN}分析时间: {Fore.WHITE}{ProfitCalculator.format_timestamp(trades[-1]['timestamp'])}")

    # 交易统计
    print_section("💰 交易统计")
    stats_table = [
        ["总交易数", pnl_data['total_trades']],
        ["买入交易", f"{pnl_data['buy_trades']} 笔"],
        ["卖出交易", f"{pnl_data['sell_trades']} 笔"],
        ["完成交易对", f"{pnl_data['completed_trades']} 对"],
        ["胜率", f"{pnl_data['win_rate']*100:.2f}%"],
        ["盈利交易", f"{pnl_data['profitable_trades']} 笔"],
        ["亏损交易", f"{pnl_data['losing_trades']} 笔"],
    ]
    print(tabulate(stats_table, tablefmt="simple", colalign=("left", "right")))

    # 盈亏数据
    print_section("📈 盈亏数据")
    pnl_table = [
        ["总盈利", f"{pnl_data['total_profit_bnb']:.4f} BNB",
         f"${pnl_data['total_profit_bnb']*600:.2f}" if pnl_data['total_profit_bnb'] > 0 else "-"],
        ["总亏损", f"{pnl_data['total_loss_bnb']:.4f} BNB",
         f"${pnl_data['total_loss_bnb']*600:.2f}" if pnl_data['total_loss_bnb'] > 0 else "-"],
        ["净盈亏", f"{pnl_data['net_profit_bnb']:.4f} BNB",
         f"${pnl_data['net_profit_bnb']*600:.2f}"],
        ["平均盈利", f"{pnl_data['avg_profit_bnb']:.4f} BNB", "-"],
        ["平均亏损", f"{pnl_data['avg_loss_bnb']:.4f} BNB", "-"],
        ["盈亏比", f"{pnl_data['profit_factor']:.2f}", "-"],
        ["平均持仓", f"{pnl_data['avg_holding_time_hours']:.2f} 小时", "-"],
    ]
    print(tabulate(pnl_table, headers=["指标", "BNB", "USD (估算)"], tablefmt="simple"))

    # 策略识别
    print_section("🤖 策略识别")

    strategy_type = strategy['strategy_type']
    confidence = strategy['confidence']

    # 用颜色表示置信度
    if confidence > 0.7:
        color = Fore.GREEN
    elif confidence > 0.4:
        color = Fore.YELLOW
    else:
        color = Fore.RED

    print(f"{Fore.CYAN}识别策略: {color}{strategy_type} {Style.RESET_ALL}(置信度: {confidence:.2%})")

    # 所有策略得分
    print(f"\n{Fore.CYAN}策略得分详情:")
    strategy_scores = sorted(strategy['strategy_scores'].items(), key=lambda x: x[1], reverse=True)
    for strat, score in strategy_scores:
        bar_length = int(score * 20)
        bar = "█" * bar_length + "░" * (20 - bar_length)
        print(f"  {strat:20s} {bar} {score:.2%}")

    # 特征分析
    print_section("🔍 特征分析")

    features = strategy['features']

    # 时间模式
    timing = features['timing_analysis']
    print(f"{Fore.CYAN}⏰ 时间模式:")
    print(f"  - 平均交易间隔: {timing['avg_interval_seconds']:.0f} 秒")
    print(f"  - 最短交易间隔: {timing['min_interval_seconds']:.0f} 秒")
    print(f"  - 最高频次: {timing['max_trades_per_hour']} 笔/小时")
    print(f"  - 高频交易: {'是' if timing['is_high_frequency'] else '否'}")

    # 代币选择
    tokens = features['token_selection']
    print(f"\n{Fore.CYAN}🎯 代币选择:")
    print(f"  - 交易代币数: {tokens['unique_tokens']} 个")
    print(f"  - 代币集中度: {tokens['top_token_concentration']*100:.1f}%")
    print(f"  - 交易风格: {'多元化' if tokens['is_diversified'] else '专注' if tokens['is_focused'] else '适中'}")

    # 仓位管理
    positions = features['position_management']
    print(f"\n{Fore.CYAN}💼 仓位管理:")
    print(f"  - 买卖比: {positions['buy_sell_ratio']:.2f}")
    print(f"  - 平均买入: {positions['avg_buy_size_bnb']:.4f} BNB")
    print(f"  - 平均卖出: {positions['avg_sell_size_bnb']:.4f} BNB")
    print(f"  - 仓位一致性: {'是' if positions['is_consistent_sizing'] else '否'}")

    # 执行速度
    speed = features['execution_speed']
    print(f"\n{Fore.CYAN}⚡ 执行速度:")
    print(f"  - 平均持仓: {speed['avg_holding_seconds']:.0f} 秒 ({speed['avg_holding_seconds']/3600:.2f} 小时)")
    print(f"  - 最短持仓: {speed['min_holding_seconds']:.0f} 秒")
    print(f"  - 超短线: {'是' if speed['is_ultra_short_term'] else '否'}")

    # 行为模式
    patterns = features['behavior_patterns']
    print(f"\n{Fore.CYAN}🎪 行为模式:")
    print(f"  - 狙击信号: {patterns['sniper_signals']}")
    print(f"  - 夹子信号: {patterns['sandwich_signals']}")
    print(f"  - 套利信号: {patterns['arbitrage_signals']}")
    print(f"  - 网格信号: {patterns['grid_signals']}")

    # 建议
    print_section("💡 策略建议")
    for i, recommendation in enumerate(strategy['recommendations'], 1):
        print(f"{Fore.GREEN}{i}. {recommendation}")

    # 示例交易
    print_section("📝 最近交易样例")
    recent_trades = trades[-5:]
    trade_table = []
    for trade in recent_trades:
        trade_table.append([
            ProfitCalculator.format_timestamp(trade['timestamp']),
            trade['type'],
            trade['dex'],
            f"{trade['amount_in']/1e18:.4f}",
            f"{trade['amount_out']/1e18:.4f}",
            trade['hash'][:10] + "..."
        ])
    print(tabulate(trade_table,
                   headers=["时间", "类型", "DEX", "输入", "输出", "交易哈希"],
                   tablefmt="simple"))

    print(f"\n{Fore.CYAN}{'='*60}\n")


def main():
    """主函数"""
    print_banner()

    parser = argparse.ArgumentParser(
        description='分析BSC链上钱包的交易策略',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py 0x1234567890123456789012345678901234567890

需要配置:
  1. 复制 .env.example 为 .env
  2. 在 https://bscscan.com/apis 申请API Key
  3. 在 .env 中填入 BSCSCAN_API_KEY
        """
    )

    parser.add_argument('address', help='要分析的BSC钱包地址')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出模式')

    args = parser.parse_args()

    # 验证地址格式
    if not args.address.startswith('0x') or len(args.address) != 42:
        print(f"{Fore.RED}✗ 无效的钱包地址格式")
        print(f"{Fore.YELLOW}提示: 地址应为 0x 开头的42位十六进制字符串")
        sys.exit(1)

    # 执行分析
    analyze_wallet(args.address)


if __name__ == '__main__':
    main()
