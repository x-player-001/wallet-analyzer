# 项目结构说明

## 目录结构

```
wallet-analyzer/
├── main.py                      # 主程序入口
├── run.bat                      # Windows启动脚本
├── requirements.txt             # Python依赖包
├── README.md                    # 项目说明
├── USAGE.md                     # 使用指南
├── PROJECT_STRUCTURE.md         # 项目结构文档
├── .env.example                 # 环境变量模板
├── .env                         # 环境变量配置（需创建）
├── .gitignore                   # Git忽略配置
└── src/                         # 源代码目录
    ├── __init__.py
    ├── config.py                # 配置管理
    ├── bsc_client.py            # BSC链客户端
    ├── dex_parser.py            # DEX交易解析器
    ├── profit_calculator.py     # 盈亏计算模块
    └── strategy_analyzer.py     # 策略分析模块
```

## 模块说明

### [main.py](main.py)
**程序主入口**
- 命令行参数解析
- 流程控制和协调
- 报告输出和格式化
- 彩色终端界面

**主要函数**：
- `analyze_wallet()` - 执行完整分析流程
- `print_analysis_report()` - 输出格式化报告

### [src/config.py](src/config.py)
**配置管理中心**

包含：
- API端点配置
- DEX合约地址
- 策略识别阈值
- 分析参数设置

**关键配置**：
```python
DEX_ROUTERS          # 支持的DEX路由地址
WBNB_ADDRESS         # WBNB合约地址
SNIPER_TIME_THRESHOLD    # 狙击判定时间
SANDWICH_BLOCK_RANGE     # 夹子判定区块范围
```

### [src/bsc_client.py](src/bsc_client.py)
**BSC区块链客户端**

功能：
- 连接BSC节点（Web3）
- 调用BscScan API
- 获取交易历史
- 查询代币信息
- 获取区块数据

**主要方法**：
- `get_normal_transactions()` - 获取普通交易
- `get_token_transfers()` - 获取代币转账
- `get_transaction_receipt()` - 获取交易收据
- `get_token_info()` - 获取代币信息

### [src/dex_parser.py](src/dex_parser.py)
**DEX交易解析器** ⭐核心模块

功能：
- 解析DEX swap交易
- 提取Transfer事件
- 判断交易方向（买/卖）
- 计算交易金额
- 识别交易对

**核心算法**：
- 通过Transfer事件日志解析代币流向
- 根据WBNB流向判断买卖方向
- 支持多种DEX协议

**主要方法**：
- `parse_wallet_transactions()` - 解析钱包所有交易
- `_parse_swap_transaction()` - 解析单笔swap
- `_parse_transfers_from_logs()` - 从日志提取转账
- `_determine_trade_direction()` - 判断买卖方向

### [src/profit_calculator.py](src/profit_calculator.py)
**盈亏计算引擎**

功能：
- 匹配买卖交易对
- 计算单笔盈亏
- 统计整体收益
- 分析持仓时间
- 按代币分类统计

**关键指标**：
- 胜率（Win Rate）
- 盈亏比（Profit Factor）
- 平均持仓时间
- ROI（投资回报率）

**主要方法**：
- `calculate_pnl()` - 计算整体盈亏
- `_get_completed_trades()` - 获取完成的交易对
- `get_token_statistics()` - 按代币统计

### [src/strategy_analyzer.py](src/strategy_analyzer.py)
**策略分析引擎** ⭐核心模块

功能：
- 时间模式分析
- 代币选择分析
- 仓位管理分析
- 执行速度分析
- 行为模式检测
- 策略类型识别

**识别的策略**：
1. TOKEN_SNIPER - 新币狙击
2. SANDWICH_BOT - 夹子机器人
3. ARBITRAGE_BOT - 套利机器人
4. GRID_TRADER - 网格交易
5. SCALPER - 超短线
6. MOMENTUM_TRADER - 趋势跟踪
7. SWING_TRADER - 波段交易

**分析维度**：
- 交易频率和时段
- 代币多样性
- 仓位大小
- 持仓周期
- 区块间隔

**主要方法**：
- `analyze_strategy()` - 综合策略分析
- `_analyze_timing_patterns()` - 时间模式
- `_analyze_token_selection()` - 代币选择
- `_analyze_position_management()` - 仓位管理
- `_analyze_execution_speed()` - 执行速度
- `_identify_strategies()` - 策略识别打分
- `_generate_recommendations()` - 生成建议

## 数据流程

```
用户输入钱包地址
    ↓
BSCClient 获取链上数据
    ↓
DEXParser 解析DEX交易
    ↓
    ├─→ ProfitCalculator 计算盈亏
    │
    └─→ StrategyAnalyzer 分析策略
            ↓
        输出分析报告
```

## 策略识别算法

### 打分机制

每种策略根据特征打分（0-1）：

```python
# 示例：新币狙击识别
if is_high_frequency and is_diversified:
    TOKEN_SNIPER_score += 0.5

if sniper_signals > 0:
    TOKEN_SNIPER_score += 0.3
```

最终选择得分最高的策略作为主要策略。

### 特征权重

不同特征对策略的贡献度不同：

**TOKEN_SNIPER**：
- 高频交易（0.5）
- 多样化代币（0.3）
- 快速买入信号（0.3）

**SANDWICH_BOT**：
- 区块接近交易（0.6）
- 极短时间间隔（0.2）

**ARBITRAGE_BOT**：
- 快速买卖（0.5）
- 超短持仓（0.3）

## 扩展点

### 1. 添加新DEX支持
修改 `config.py` 中的 `DEX_ROUTERS`

### 2. 自定义策略规则
修改 `strategy_analyzer.py` 中的 `_identify_strategies()`

### 3. 改进盈亏计算
在 `profit_calculator.py` 中添加价格API

### 4. 增加可视化
集成 matplotlib 生成图表

### 5. 实时监控
添加 WebSocket 监听新交易

## 技术栈

- **Web3.py** - 区块链交互
- **Requests** - API调用
- **Pandas** - 数据处理
- **Colorama** - 终端彩色输出
- **Tabulate** - 表格格式化

## 性能优化

1. **缓存机制** - 缓存代币信息和价格数据
2. **批量查询** - 减少API调用次数
3. **并行处理** - 多线程解析交易
4. **限流保护** - API调用间隔控制

## 安全考虑

1. **API密钥保护** - 使用环境变量
2. **输入验证** - 验证钱包地址格式
3. **错误处理** - 完整的异常捕获
4. **限流遵守** - 遵守API限制
