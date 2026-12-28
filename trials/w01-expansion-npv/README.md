# 试跑 W-01：1000 万元扩产线，5 年账能不能扛住？

> **演示算例（D 级假设）**：全部参数为假设，不对应任何真实企业或真实项目，不可引用为事实。只用于跑通「任务卡 → 数据/假设 → 本机建模 → results.json → ECharts 图卡 → 红队 → 验收」全链。

- 在线图卡：<https://zhanglingshare.github.io/boluo-lab/trials/w01-expansion-npv/visual.html>
- 截图：`card.png`

## 关键结果（N = 20,000，seed = 20261229）

| 指标 | 数值 |
|---|---|
| P(5 年 NPV > 0) | 29.4% |
| NPV P10 / P50 / P90 | -402 / -132.3 / +197 万元 |
| 不含期末残值的 P(NPV>0) | 5.8% |
| 5 年内累计现金流为负的概率 | 100%（P5 = -1179 万元） |
| 最敏感假设 | 营收/投资比 k（+89.4pp），其次 m（+66.7pp）、U（+60.6pp） |

## 文件

| 文件 | 说明 |
|---|---|
| `01_任务卡.md` | 任务卡与 G0–G5 检查门 |
| `params.json` | 参数表（全部 D 级假设） |
| `model.py` | 本机蒙特卡洛（numpy/scipy），固定种子 |
| `results.json` | 指标、直方图、龙卷风、Spearman 相关 |
| `make_card.py` / `visual.html` | 单页图卡（ECharts 5.5.1 本地文件，离线可开） |
| `card.png` | 1600×1000 截图 |
| `redteam.md` / `redteam_meta.json` | 火山方舟免费链红队意见（deepseek-v4-pro-ga-260813，free=true，未动付费额度） |
| `run_manifest.json` | 留痕：种子、路径数、sha16、检查门、红队元数据 |

## 复核与复算

```bash
pip install numpy scipy
python model.py      # 产出 results.json，sha16 应为 0b45bc943e9e1ce3
python make_card.py  # 重新生成 visual.html
```

## 边界与待补

- 红队 3 条中：第 2 条「营运资金期末不回收」不成立（模型已在第 5 年末回收 WC）；第 1 条（k 是达产口径还是实际口径）与第 3 条（残值未扣处置税）成立，待下一轮写入口径说明并补「同类产线 5 年二手处置价」真实数据。
- 宇泰内网 AI 中转网关在线，但当前工作台只暴露 `kind:'3d'` 任务入口，本局红队走了方舟免费链；如需 GLM-4.5-Air 参与文本红队，要先给 HCY02 连接器加 text 任务类型。