# BSC Wallet Trading Strategy Analyzer

分析BSC链上钱包的交易策略，识别自动交易机器人的行为模式。

## 功能特点

- 获取钱包所有DEX交易历史
- 解析PancakeSwap等主流DEX的交易
- 计算盈亏和胜率
- 识别交易策略类型（狙击、套利、趋势跟踪等）
- 分析时间模式和资金管理特征

## 安装

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 BscScan API Key
```

## 使用

```bash
python main.py <钱包地址>
```

## 识别的策略类型

1. **Token Sniper** - 新币狙击，极快的买入速度
2. **Sandwich Attack** - 夹子攻击，前后跑单
3. **Arbitrage** - 跨DEX套利
4. **Momentum Trading** - 趋势跟踪
5. **Grid Trading** - 网格交易
6. **Liquidity Sniper** - 流动性添加时立即买入
