# 使用指南

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置API密钥

```bash
# 复制配置模板
cp .env.example .env

# 编辑 .env 文件
# 在 https://bscscan.com/apis 申请免费的API Key
# 将 API Key 填入 BSCSCAN_API_KEY
```

### 3. 运行分析

```bash
# 方式1: 直接运行Python
python main.py 0xYourWalletAddress

# 方式2: 使用启动脚本（Windows）
run.bat 0xYourWalletAddress
```

## 分析结果说明

### 识别的策略类型

1. **TOKEN_SNIPER** (新币狙击)
   - 在新币添加流动性后极快买入
   - 特征：高频交易、多样化代币
   - 需要：区块链监听、抢跑能力

2. **SANDWICH_BOT** (夹子机器人)
   - 在大额交易前后进行买卖
   - 特征：区块接近的交易对
   - 风险：可能违反平台规则

3. **ARBITRAGE_BOT** (套利机器人)
   - 跨DEX价格差套利
   - 特征：极短持仓时间、快速买卖
   - 优化：使用闪电贷放大收益

4. **GRID_TRADER** (网格交易)
   - 在价格区间反复买卖
   - 特征：重复交易同一代币、买卖次数接近
   - 适合：震荡市场

5. **SCALPER** (超短线剥头皮)
   - 频繁进出赚取小额价差
   - 特征：高频+超短持仓
   - 关键：低交易成本

6. **MOMENTUM_TRADER** (趋势跟踪)
   - 跟随市场趋势方向
   - 特征：持仓较长、买入多于卖出

7. **SWING_TRADER** (波段交易)
   - 中期持仓，关注趋势
   - 特征：持仓时间超过1天

## 关键指标解释

### 胜率
```
胜率 = 盈利交易数 / 总完成交易数
```
高胜率（>60%）通常表示策略有效

### 盈亏比
```
盈亏比 = 总盈利 / 总亏损
```
盈亏比 > 1 表示整体盈利

### 持仓时间
- **<5分钟**: 超短线/套利
- **5分钟-1小时**: 短线交易
- **1-24小时**: 日内交易
- **>24小时**: 波段/长线

### 交易频率
- **>10笔/小时**: 高频交易
- **3-10笔/小时**: 活跃交易
- **<3笔/小时**: 低频交易

## 进阶功能

### 自定义分析参数

编辑 [.env](.env) 文件：

```env
# 最少交易数阈值
MIN_TRANSACTIONS=10

# 分析天数
ANALYSIS_DAYS=30
```

编辑 [src/config.py](src/config.py) 调整策略识别阈值：

```python
SNIPER_TIME_THRESHOLD = 300      # 狙击判定时间（秒）
SANDWICH_BLOCK_RANGE = 2         # 夹子判定区块范围
ARBITRAGE_TIME_THRESHOLD = 60    # 套利判定时间（秒）
HIGH_FREQUENCY_TRADES = 10       # 高频交易阈值（笔/小时）
```

## 常见问题

### Q: 为什么没有找到交易？
A: 可能原因：
- 钱包地址没有DEX交易记录
- 只有转账没有实际swap交易
- BscScan API配额用完

### Q: 分析很慢怎么办？
A:
- 使用付费的BscScan API提高速率
- 使用自己的BSC节点
- 限制分析的交易数量

### Q: 盈亏计算不准确？
A: 当前是简化计算，后续改进：
- 精确的代币价格获取
- 更复杂的仓位匹配算法
- 考虑滑点和手续费

### Q: 如何复现某个策略？
A: 根据识别的策略类型：
1. 研究特征参数（持仓时间、交易频率等）
2. 分析代币选择偏好
3. 实现相应的监控和执行逻辑
4. 在测试网先验证

## 扩展开发

### 添加新的DEX支持

编辑 [src/config.py](src/config.py)，添加路由地址：

```python
DEX_ROUTERS = {
    'YourDEX': '0xRouterAddress',
}
```

### 自定义策略识别规则

编辑 [src/strategy_analyzer.py](src/strategy_analyzer.py)，在 `_identify_strategies` 方法中添加规则。

### 导出数据

可以修改代码保存为CSV/JSON：

```python
import json

# 在 main.py 中添加
with open('analysis_result.json', 'w') as f:
    json.dump({
        'trades': trades,
        'pnl': pnl_data,
        'strategy': strategy_result
    }, f, indent=2)
```

## 安全提示

1. **不要公开API密钥** - .env文件已在.gitignore中
2. **谨慎使用识别的策略** - 某些策略可能违反规则
3. **做好风险管理** - 链上数据仅供参考
4. **测试后再实盘** - 先在测试网验证策略

## 技术支持

遇到问题？
- 检查 Python 版本（推荐 3.8+）
- 确认依赖安装完整
- 查看错误日志详情
- 提交 Issue 描述问题
