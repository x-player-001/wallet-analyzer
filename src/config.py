"""配置管理模块"""
import os
from dotenv import load_dotenv

load_dotenv()

# API配置
BSC_RPC_URL = os.getenv('BSC_RPC_URL', 'https://bsc-dataseed.binance.org/')
BSCSCAN_API_KEY = os.getenv('BSCSCAN_API_KEY', '')

# BSCScan API端点
BSCSCAN_API_URL = 'https://api.bscscan.com/api'

# 常用DEX合约地址 (BSC主网)
DEX_ROUTERS = {
    'PancakeSwap_V2': '0x10ED43C718714eb63d5aA57B78B54704E256024E',
    'PancakeSwap_V3': '0x13f4EA83D0bd40E75C8222255bc855a974568Dd4',
    'BiSwap': '0x3a6d8cA21D1CF76F653A67577FA0D27453350dD8',
    'ApeSwap': '0xcF0feBd3f17CEf5b47b0cD257aCf6025c5BFf3b7',
    'BakerySwap': '0xCDe540d7eAFE93aC5fE6233Bee57E1270D3E330F',
}

# WBNB地址
WBNB_ADDRESS = '0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c'

# 分析参数
MIN_TRANSACTIONS = int(os.getenv('MIN_TRANSACTIONS', '10'))
ANALYSIS_DAYS = int(os.getenv('ANALYSIS_DAYS', '30'))

# 策略识别阈值
SNIPER_TIME_THRESHOLD = 300  # 新币添加流动性后300秒内买入视为狙击
SANDWICH_BLOCK_RANGE = 2  # 前后2个区块内的交易可能是夹子攻击
ARBITRAGE_TIME_THRESHOLD = 60  # 60秒内买卖同一代币可能是套利
HIGH_FREQUENCY_TRADES = 10  # 每小时超过10笔交易视为高频
