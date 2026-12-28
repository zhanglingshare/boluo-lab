# 红队意见（W-01 试跑）

- 通道：火山方舟免费额度链（freefirst，allow_paid=False）
- 模型：deepseek-v4-pro-ga-260813
- 是否免费额度：True
- 用量：{'completion_tokens': 3043, 'prompt_tokens': 513, 'total_tokens': 3556, 'prompt_tokens_details': {'cached_tokens': 0}, 'completion_tokens_details': {'reasoning_tokens': 2855}}
- 时间：2026-12-29T04:20:07+08:00

①三条：  
1）k、爬坡、U口径重叠：若k是达产口径，再乘爬坡和U会低估收入；若k是实际口径，则重复折扣，NPV对k最敏感，结论偏负。  
2）营运资金只按营收比例做年流出、期末不回收，直接导致5年累计现金流全负，NPV被系统性压低。  
3）残值Tri(0.20,0.40,0.60)对5年专用产线偏乐观，且未扣处置税费；不含残值仅5.8%，结论明显被残值上偏。

②替代解释：最可能错在现金流口径而非经营本身——NWC不回、残值高估，造成“经营亏损靠残值翻盘”。

③最该补：同类产线第5年真实二手处置价/处置费率。