"""抓取上海金 Au9999 日线，生成 data/gold.json（供 site_gen 渲染「黄金专区」）

数据源：东方财富行情接口 secid=118.Au9999（沪金 9999，单位 元/克）
用法：python gold.py
"""
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(DATA, "gold.json")

URL = ("http://push2his.eastmoney.com/api/qt/stock/kline/get?secid=118.Au9999"
       "&fields1=f1,f2&fields2=f51,f53&klt=101&fqt=1&lmt=320&end=20500101")
HEAD = {"User-Agent": "Mozilla/5.0", "Referer": "https://quote.eastmoney.com/"}


def fetch():
    req = urllib.request.Request(URL, headers=HEAD)
    j = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace"))
    ks = (j.get("data") or {}).get("klines") or []
    out = []
    for k in ks:
        parts = k.split(",")
        if len(parts) >= 2:
            try:
                out.append([parts[0], float(parts[1])])
            except ValueError:
                continue
    return out


def analyze(series):
    c = [x[1] for x in series]

    def chg(n):
        return (c[-1] / c[-1 - n] - 1) * 100 if len(c) > n else None

    ma20 = sum(c[-20:]) / min(20, len(c))
    ma60 = sum(c[-60:]) / min(60, len(c))
    hi, lo = max(c), min(c)
    last = c[-1]
    pct_rank = (last - lo) / (hi - lo) * 100 if hi > lo else 50
    d20, d60 = chg(20), chg(60)
    dd = (last / hi - 1) * 100

    bits = [f"黄金9999 最新 <b>{last:.2f}</b> 元/克"]
    if d20 is not None:
        bits.append(f"近20日 {d20:+.1f}%")
    if d60 is not None:
        bits.append(f"近60日 {d60:+.1f}%")
    bits.append(f"一年区间 {lo:.0f}–{hi:.0f}，距高点 {dd:+.1f}%，处于区间 {pct_rank:.0f}% 分位")

    if last >= ma20 and (d20 or 0) > 0:
        view = "短线站在 20 日均线上方、趋势未破，回踩均线不破可继续持有或分批加；不追单日大阳。"
    elif last >= ma20:
        view = "价格在 20 日均线上方但月内动力偏弱，宜持有观察，等放量突破再追加。"
    elif last > ma60:
        view = "跌破 20 日均线、仍在 60 日均线上方，属上涨中的回调，等重回 20 日均线再介入。"
    else:
        view = "已跌破 20/60 日均线，中期趋势转弱，减仓为主，等右侧信号（重新站上 20 日均线）再考虑。"

    tail = "关注美联储议息（12/10）与实际利率变化，金价对美元和降息预期最敏感。"
    return "；".join(bits) + "。" + view + tail


def main():
    series = fetch()
    if not series:
        print("!! 黄金数据获取失败，保留旧文件")
        return 1
    data = {"name": "黄金9999", "unit": "元/克",
            "updated": time.strftime("%Y-%m-%d %H:%M"),
            "series": series, "text": analyze(series)}
    os.makedirs(DATA, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    print(f"[OK] 金价 {len(series)} 条，最新 {series[-1][0]} {series[-1][1]:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
