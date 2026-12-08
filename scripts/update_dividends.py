import json
import re
import time
import urllib.request
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))

STOCKS = [
    ("005930", "삼성전자", 4),
    ("005935", "삼성전자우", 4),
    ("000660", "SK하이닉스", 4),
    ("005380", "현대차", 4),
    ("005387", "현대차2우B", 4),
    ("000270", "기아", 1),
    ("105560", "KB금융", 4),
    ("055550", "신한지주", 4),
    ("086790", "하나금융지주", 4),
    ("316140", "우리금융지주", 4),
    ("024110", "기업은행", 1),
    ("138930", "BNK금융지주", 2),
    ("175330", "JB금융지주", 4),
    ("000810", "삼성화재", 1),
    ("032830", "삼성생명", 1),
    ("005830", "DB손해보험", 1),
    ("138040", "메리츠금융지주", 1),
    ("071050", "한국금융지주", 1),
    ("005940", "NH투자증권", 1),
    ("039490", "키움증권", 1),
    ("006800", "미래에셋증권", 1),
    ("030200", "KT", 4),
    ("017670", "SK텔레콤", 4),
    ("032640", "LG유플러스", 2),
    ("005490", "POSCO홀딩스", 4),
    ("033780", "KT&G", 2),
    ("010950", "S-Oil", 2),
    ("096770", "SK이노베이션", 1),
    ("078930", "GS", 1),
    ("003550", "LG", 1),
    ("028260", "삼성물산", 1),
    ("034020", "두산에너빌리티", 1),
    ("272210", "한화시스템", 1),
    ("012450", "한화에어로스페이스", 1),
    ("010140", "삼성중공업", 1),
    ("329180", "HD현대중공업", 1),
    ("035420", "NAVER", 1),
    ("035720", "카카오", 1),
    ("068270", "셀트리온", 1),
    ("373220", "LG에너지솔루션", 1),
    ("009150", "삼성전기", 1),
    ("010130", "고려아연", 2),
    ("088980", "맥쿼리인프라", 2),
    ("004990", "롯데지주", 1),
    ("018260", "삼성에스디에스", 1),
    ("458730", "TIGER 미국배당다우존스", 12),
    ("466940", "TIGER 은행고배당플러스TOP10", 12),
    ("446720", "SOL 미국배당다우존스", 12),
    ("441640", "KODEX 미국배당프리미엄액티브", 12),
    ("210780", "TIGER 코스피고배당", 1),
]


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode("utf-8"))


def parse_num(text: str):
    if not text:
        return 0.0
    cleaned = re.sub(r"[^0-9.]", "", str(text))
    return float(cleaned) if cleaned else 0.0


def main():
    items = []
    for code, name, freq in STOCKS:
        try:
            basic = fetch_json(f"https://m.stock.naver.com/api/stock/{code}/basic")
            integ = fetch_json(f"https://m.stock.naver.com/api/stock/{code}/integration")
            price = int(parse_num(basic.get("closePrice", "0")))
            stock_name = basic.get("stockName") or name

            infos = integ.get("totalInfos", [])
            div_year = 0
            div_yield = 0.0
            div_desc = ""
            for info in infos:
                if info.get("code") == "dividend":
                    div_year = int(parse_num(info.get("value", "0")))
                    div_desc = info.get("valueDesc") or ""
                elif info.get("code") == "dividendYieldRatio":
                    div_yield = parse_num(info.get("value", "0"))
                    if not div_desc:
                        div_desc = info.get("valueDesc") or ""

            if price > 0:
                items.append({
                    "code": code,
                    "name": stock_name,
                    "price": price,
                    "divYear": div_year,
                    "divYield": round(div_yield, 2),
                    "freq": freq,
                    "desc": div_desc,
                })
        except Exception as e:
            print(f"Skip {code} {name}: {e}")
        time.sleep(0.1)

    payload = {
        "updatedAt": datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),
        "count": len(items),
        "stocks": items,
    }
    with open("dividends.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(items)} stocks to dividends.json")


if __name__ == "__main__":
    main()
