# -*- coding: utf-8 -*-
"""把 results.json + redteam.md 注入单页 HTML 图卡（本地 ECharts，离线可用）"""
import json, os, html, re

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json"), encoding="utf-8"))
M = R["metrics"]
RT_PATH = os.path.join(HERE, "redteam.md")
rt = ""
if os.path.exists(RT_PATH):
    raw = open(RT_PATH, encoding="utf-8").read()
    raw = re.sub(r"^#.*$", "", raw, flags=re.M)
    if "①" in raw:
        raw = raw[raw.find("①"):]
    rt = raw.strip()
esc = lambda s: html.escape(s)
rt_html = "<br>".join(esc(line) for line in rt.splitlines() if line.strip())[:1400] or "（红队意见生成中/未返回）"
sha = json.load(open(os.path.join(HERE, "run_manifest.json"), encoding="utf-8"))["results_sha256_16"]

data_js = json.dumps({
    "hist": M["hist"], "tornado": M["tornado"], "corr": M["corr"],
    "p": M["p_npv_positive"], "p0": M["p_npv_positive_no_resid"],
    "p50": M["npv_p50"], "p10": M["npv_p10"], "p90": M["npv_p90"],
}, ensure_ascii=False)

TPL = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>博罗决策风洞 · 试跑 W-01</title>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{width:1600px;height:1000px;overflow:hidden;font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
    background:radial-gradient(1200px 520px at 50% -8%, #2a3342 0%, #141922 42%, #0a0d13 100%);color:#e8edf5}
  .stage{position:relative;width:1600px;height:1000px;padding:38px 54px 30px;}
  .spot{position:absolute;inset:0;background:radial-gradient(620px 260px at 50% 0%, rgba(120,170,255,.18), transparent 70%);pointer-events:none}
  .kicker{font-size:20px;letter-spacing:3px;color:#9fb3cc;display:flex;gap:14px;align-items:center}
  .grade{font-size:15px;letter-spacing:1px;background:rgba(251,191,36,.14);color:#fbbf24;border:1px solid rgba(251,191,36,.45);padding:3px 10px;border-radius:999px}
  h1{font-size:52px;font-weight:900;letter-spacing:1px;margin-top:12px;color:#fff;text-shadow:0 4px 0 rgba(0,0,0,.45),0 0 26px rgba(120,180,255,.25)}
  h1 em{font-style:normal;color:#fbbf24}
  .kpis{display:flex;gap:22px;margin-top:22px;align-items:flex-end}
  .kpi{background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(255,255,255,.02));border:1px solid rgba(255,255,255,.12);
    border-radius:18px;padding:16px 26px 14px;min-width:250px;box-shadow:0 17px 40px rgba(0,0,0,.35)}
  .kpi.main{border-color:rgba(251,191,36,.55);background:linear-gradient(160deg,rgba(251,191,36,.14),rgba(251,191,36,.03))}
  .num{font-size:74px;font-weight:900;line-height:1;color:#fbbf24;font-variant-numeric:tabular-nums;letter-spacing:-1px}
  .kpi:not(.main) .num{font-size:58px;color:#fff}
  .num.red{color:#ff5b5b}.num.amber{color:#fbbf24}
  .lbl{font-size:19px;color:#aebccf;margin-top:8px;letter-spacing:1px}
  .charts{display:flex;gap:24px;margin-top:20px}
  .panel{background:linear-gradient(170deg,rgba(255,255,255,.055),rgba(255,255,255,.015));border:1px solid rgba(255,255,255,.10);
    border-radius:18px;padding:10px 8px 4px;box-shadow:0 20px 44px rgba(0,0,0,.38)}
  #hist{width:790px;height:340px}
  #tornado{width:660px;height:340px}
  .redteam{margin-top:20px;background:rgba(255,91,91,.07);border:1px solid rgba(255,91,91,.32);border-left:6px solid #ff5b5b;
    border-radius:14px;padding:11px 20px;font-size:16.5px;line-height:1.5;color:#f1d9d9;max-height:212px;overflow:hidden}
  .audit{margin-top:4px;color:#fbbf24;font-size:14.5px;letter-spacing:.3px}
  .redteam b{color:#ff8d8d;letter-spacing:1px}
  .foot{position:absolute;left:54px;right:54px;bottom:22px;display:flex;justify-content:space-between;align-items:center;font-size:15px;color:#7f90a6}
  .stamp{background:#d9342b;color:#fff;font-weight:800;font-size:19px;letter-spacing:2px;padding:7px 18px;border-radius:10px;box-shadow:0 6px 20px rgba(217,52,43,.45)}
</style></head><body>
<div class="stage">
  <div class="spot"></div>
  <div class="kicker"><span>博罗决策风洞 · 试跑任务卡 W-01</span><span class="grade">D 级演示算例 · 非真实企业数据</span></div>
  <h1>1000 万扩产线：<em>三成</em>情形能赚，先别急着签</h1>
  <div class="kpis">
    <div class="kpi main"><div class="num" id="k1">29.4%</div><div class="lbl">5 年 NPV &gt; 0 的概率（2 万条路径）</div></div>
    <div class="kpi"><div class="num red" id="k2">-132 万</div><div class="lbl">NPV 中位（P10 / P90：-402 / +197 万）</div></div>
    <div class="kpi"><div class="num amber" id="k3">5.8%</div><div class="lbl">不含期末残值时 P(NPV&gt;0)</div></div>
  </div>
  <div class="charts">
    <div class="panel"><div id="hist"></div></div>
    <div class="panel"><div id="tornado"></div></div>
  </div>
  <div class="redteam"><b>红队意见（方舟免费链）：</b><span id="rt">__RT__</span><div class="audit">豆包 G5 核对：第 2 条不成立——模型已把第 5 年末营运资金计入回收（tail = WC₅ + 残值）；第 1、3 条成立，回写为参数口径说明与残值处置税待补。</div></div>
  <div class="foot"><span>本机 Python 蒙特卡洛 · 种子 20261229 · results sha16 __SHA__ · 参数全部 D 级假设 · 模拟不是预测</span><span class="stamp">凌哥决策模拟推演</span></div>
</div>
<script src="./assets/echarts.min.js"></script>
<script>
const D = __DATA__;
const fmt = v => (v>0?'+':'') + v + ' 万';
document.getElementById('k1').textContent = (D.p*100).toFixed(1)+'%';
document.getElementById('k2').textContent = D.p50 + ' 万';
document.getElementById('k3').textContent = (D.p0*100).toFixed(1)+'%';
const hist = echarts.init(document.getElementById('hist'));
hist.setOption({
  backgroundColor:'transparent',
  title:{text:'5 年 NPV 分布（万元）',left:14,top:8,textStyle:{color:'#cfdcee',fontSize:19,fontWeight:700}},
  grid:{left:52,right:20,top:56,bottom:36},
  tooltip:{trigger:'axis',formatter: p=> 'NPV '+p[0].axisValue+' 万<br>路径数：'+p[0].data},
  xAxis:{type:'category',data:D.hist.centers.map(c=>Math.round(c)),axisLabel:{color:'#8ea2ba',interval:4},axisLine:{lineStyle:{color:'#3b4657'}}},
  yAxis:{type:'value',axisLabel:{color:'#8ea2ba'},splitLine:{lineStyle:{color:'rgba(255,255,255,.07)'}}},
  series:[{type:'bar',data:D.hist.counts,barWidth:'78%',
    itemStyle:{borderRadius:[3,3,0,0],color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#fbbf24'},{offset:1,color:'rgba(251,191,36,.25)'}])},
    markLine:{silent:true,symbol:'none',lineStyle:{color:'#ff5b5b',width:2,type:'dashed'},label:{color:'#ff8d8d',formatter:'0 线',position:'insideEndTop'},data:[{xAxis: (()=>{const i=D.hist.centers.findIndex(c=>c>=0);return i<0?D.hist.centers.length-1:Math.max(0,i-1);})()}]}}]
});
const names = {k:'营收/投资比 k',m:'边际贡献率 m',U:'产能利用率 U',delta:'价格侵蚀 δ',f:'固定费用 f',r:'折现率 r',resid:'期末残值'};
const T = D.tornado.map(t=>({name:names[t.name]||t.name, low:t.p_low*100, high:t.p_high*100, d:t.delta_pp}));
const base = T.map(t=>Math.min(t.low,t.high));
const diff = T.map(t=>Math.abs(t.high-t.low));
const tor = echarts.init(document.getElementById('tornado'));
tor.setOption({
  backgroundColor:'transparent',
  title:{text:'哪个假设最能翻盘？P(NPV>0) 单参数极值',left:14,top:8,textStyle:{color:'#cfdcee',fontSize:19,fontWeight:700}},
  grid:{left:118,right:58,top:58,bottom:36},
  tooltip:{trigger:'axis',axisPointer:{type:'shadow'},formatter:p=>{const i=p[0].dataIndex;return T[i].name+'<br>低值：'+T[i].low.toFixed(1)+'%　高值：'+T[i].high.toFixed(1)+'%'} },
  xAxis:{type:'value',min:0,max:100,axisLabel:{color:'#8ea2ba',formatter:'{value}%'},splitLine:{lineStyle:{color:'rgba(255,255,255,.07)'}}},
  yAxis:{type:'category',inverse:true,data:T.map(t=>t.name),axisLabel:{color:'#cfdcee',fontSize:16},axisLine:{lineStyle:{color:'#3b4657'}}},
  series:[
    {type:'bar',stack:'t',data:base,itemStyle:{color:'transparent'},silent:true},
    {type:'bar',stack:'t',data:diff.map((d,i)=>({value:d,itemStyle:{color:T[i].high>=T[i].low?'#fbbf24':'#38bdf8',borderRadius:6}})),barWidth:22,
      label:{show:true,position:'right',color:'#dfe9f7',fontSize:15,formatter:p=>'+'+ (p.value).toFixed(1) +'pp'}}
  ]
});
</script>
<script>
window.__CARD_READY__ = true;
</script>
</body></html>
"""
out = TPL.replace("__DATA__", data_js).replace("__SHA__", sha).replace("__RT__", rt_html)
open(os.path.join(HERE, "visual.html"), "w", encoding="utf-8").write(out)
print("visual.html written", len(out))