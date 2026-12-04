"""쿠팡 파트너스 Open API로 선물 페이지 링크 만들기.

GitHub Secrets의 COUPANG_ACCESS_KEY / COUPANG_SECRET_KEY 로 딥링크를 만들어 data/coupang.json에 저장합니다.
- 선물 페이지(gift/index.html)의 data-q 검색어마다 쿠팡 검색 주소를 파트너스 링크로 바꿉니다.
- 이미 만든 링크는 다시 만들지 않습니다(하루 1번 확인).
- 키가 없거나 API가 거절하면 지난 파일을 그대로 두고 이유만 남깁니다.
"""
import hashlib, hmac, json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta

AK, SK = os.environ.get("COUPANG_ACCESS_KEY", "").strip(), os.environ.get("COUPANG_SECRET_KEY", "").strip()
HOST = "https://api-gateway.coupang.com"
PATH = "/v2/providers/affiliate_open_api/apis/openapi/v1/deeplink"
KST = timezone(timedelta(hours=9))
OUT = "data/coupang.json"


def auth(method, path, query=""):
    dt = time.strftime("%y%m%dT%H%M%SZ", time.gmtime())
    sig = hmac.new(SK.encode(), (dt + method + path + query).encode(), hashlib.sha256).hexdigest()
    return f"CEA algorithm=HmacSHA256, access-key={AK}, signed-date={dt}, signature={sig}"


def deeplink(urls):
    req = urllib.request.Request(HOST + PATH, data=json.dumps({"coupangUrls": urls}).encode(), method="POST",
                                 headers={"Authorization": auth("POST", PATH), "Content-Type": "application/json;charset=UTF-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


SPATH = "/v2/providers/affiliate_open_api/apis/openapi/v1/products/search"


def search(kw):
    q = "keyword=" + urllib.parse.quote(kw) + "&limit=10"  # API 최대 10개
    req = urllib.request.Request(HOST + SPATH + "?" + q, headers={"Authorization": auth("GET", SPATH, q), "Content-Type": "application/json;charset=UTF-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def do_search(old, now):
    """선물 페이지의 data-kw 검색어마다 쿠팡 검색 상위 10개(하루 1번)."""
    S = old.get("search", {})
    kws = sorted(set(re.findall(r'data-kw="([^"]+)"', open("gift/index.html", encoding="utf-8").read())))
    t = datetime.now(KST)
    todo = [k for k in kws if k not in S or (t - datetime.strptime(S[k]["t"], "%Y-%m-%d %H:%M").replace(tzinfo=KST)).total_seconds() > 20 * 3600]
    err = ""
    for k in todo[:8]:  # 검색 API는 시간당 호출 수가 적음
        try:
            res = search(k)
        except urllib.error.HTTPError as e:
            err = f"search HTTP {e.code} {e.read().decode(errors='ignore')[:200]}"; break
        except Exception as e:
            err = "search " + str(e)[:200]; break
        if str(res.get("rCode")) != "0":
            err = f"search {res.get('rCode')} {res.get('rMessage')}"; break
        items = []
        for d in (res.get("data") or {}).get("productData", [])[:10]:
            items.append({"name": d.get("productName", ""), "price": d.get("productPrice"), "img": d.get("productImage", ""),
                          "url": d.get("productUrl", ""), "rocket": bool(d.get("isRocket")), "free": bool(d.get("isFreeShipping"))})
        if items:
            S[k] = {"t": now, "items": items}
        print("search", k, len(items))
        time.sleep(2)
    for k in list(S):
        if k not in kws:
            del S[k]
    return S, err


def main():
    try:
        old = json.load(open(OUT, encoding="utf-8"))
    except Exception:
        old = {"links": {}}
    links = old.get("links", {})
    qs = sorted(set(re.findall(r'data-q="([^"]+)"', open("gift/index.html", encoding="utf-8").read())))
    need = [q for q in qs if q not in links]
    now = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    if not AK or not SK:
        print("COUPANG 키가 없어 건너뜀"); return
    made, err = 0, ""
    for i in range(0, len(need), 10):
        part = need[i:i + 10]
        urls = ["https://www.coupang.com/np/search?q=" + urllib.parse.quote(q) for q in part]
        try:
            res = deeplink(urls)
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code} {e.read().decode(errors='ignore')[:300]}"; break
        except Exception as e:
            err = str(e)[:300]; break
        if str(res.get("rCode")) != "0":
            err = f"{res.get('rCode')} {res.get('rMessage')}"; break
        for q, d in zip(part, res.get("data", [])):
            if d.get("shortenUrl"):
                links[q] = d["shortenUrl"]; made += 1
        time.sleep(1)
    S, serr = do_search(old, now)
    out = {"updated": now, "source": "쿠팡 파트너스 Open API", "links": links, "search": S, "error": (err + " " + serr).strip()}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("made", made, "total", len(links), "error", err or "-")


if __name__ == "__main__":
    main()
