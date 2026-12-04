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


LEDGER = "data/coupang_calls.json"
HOURLY_MAX = 20  # 쿠팡 정책: 1시간 30회 이상이면 24시간 정지 → 여유 있게 20회


def _ledger():
    try:
        L = json.load(open(LEDGER))
    except Exception:
        L = []
    cut = time.time() - 3600
    return [t for t in L if t > cut]


def can_call():
    return len(_ledger()) < HOURLY_MAX


def mark_call():
    L = _ledger()
    L.append(time.time())
    json.dump(L, open(LEDGER, "w"))


def auth(method, path, query=""):
    dt = time.strftime("%y%m%dT%H%M%SZ", time.gmtime())
    sig = hmac.new(SK.encode(), (dt + method + path + query).encode(), hashlib.sha256).hexdigest()
    return f"CEA algorithm=HmacSHA256, access-key={AK}, signed-date={dt}, signature={sig}"


def deeplink(urls):
    mark_call()
    req = urllib.request.Request(HOST + PATH, data=json.dumps({"coupangUrls": urls}).encode(), method="POST",
                                 headers={"Authorization": auth("POST", PATH), "Content-Type": "application/json;charset=UTF-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


SPATH = "/v2/providers/affiliate_open_api/apis/openapi/v1/products/search"


def search(kw):
    if not can_call():
        raise RuntimeError("시간당 호출 한도에 가까워 멈춤")
    mark_call()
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
    for k in todo[:4]:  # 한 번에 4개까지(나머지는 다음 실행에)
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


DEAL = "data/deal.json"
TRACK = {
    "baby": ["하기스 네이처메이드 기저귀", "하기스 맥스드라이 기저귀", "팸퍼스 하이브리드 기저귀", "보솜이 천연코튼 기저귀",
             "마미포코 기저귀", "몽드드 물티슈", "베베숲 물티슈", "순수한면 물티슈", "매일 앱솔루트 명작 분유",
             "일동후디스 산양분유", "남양 아이엠마더 분유", "아토팜 로션"],
    "pet": ["로얄캐닌 미니 인도어 어덜트", "로얄캐닌 인도어 고양이 사료", "ANF 6free 강아지 사료", "나우 그레인프리 강아지 사료",
            "캐츠랑 고양이 사료", "이나바 츄르", "그리니즈 덴탈껌", "강아지 배변패드 대용량", "두부모래 고양이",
            "벤토나이트 고양이 모래", "하림펫푸드 더리얼", "캣잎 고양이 장난감"],
}
TRACK_PER_RUN = 4


def deals(now):
    try:
        D = json.load(open(DEAL, encoding="utf-8"))
    except Exception:
        D = {"items": {}}
    I = D.setdefault("items", {})
    gift = sorted(set(re.findall(r'data-q="([^"]+)"', open("gift/index.html", encoding="utf-8").read())))
    want = [(c, k) for c in TRACK for k in TRACK[c]] + [("gift", k) for k in gift]
    keys = {f"{c}|{k}" for c, k in want}
    for key in list(I):
        if key not in keys:
            del I[key]
    today = now[:10]
    todo = [(c, k) for c, k in want if I.get(f"{c}|{k}", {}).get("day") != today]
    todo.sort(key=lambda ck: I.get(f"{ck[0]}|{ck[1]}", {}).get("day", ""))
    err, n = "", 0
    for c, k in todo[:TRACK_PER_RUN]:
        try:
            res = search(k)
        except urllib.error.HTTPError as e:
            err = f"deal HTTP {e.code} {e.read().decode(errors='ignore')[:150]}"; break
        except Exception as e:
            err = "deal " + str(e)[:150]; break
        if str(res.get("rCode")) != "0":
            err = f"deal {res.get('rCode')} {res.get('rMessage')}"; break
        rows = (res.get("data") or {}).get("productData", []) or []
        it = I.setdefault(f"{c}|{k}", {"cat": c, "kw": k, "hist": [], "miss": 0})
        hit = next((d for d in rows if str(d.get("productId")) == str(it.get("pid"))), None) if it.get("pid") else None
        if not hit and rows and (not it.get("pid") or it.get("miss", 0) >= 3):
            hit = rows[0]
            if it.get("pid") and str(hit.get("productId")) != str(it.get("pid")):
                it["hist"] = []  # 다른 상품으로 바뀌면 기록 새로
            it["pid"] = hit.get("productId")
        if hit:
            it.update({"name": hit.get("productName", ""), "img": hit.get("productImage", ""), "url": hit.get("productUrl", ""),
                       "rocket": bool(hit.get("isRocket")), "miss": 0})
            p = hit.get("productPrice")
            if p:
                h = [x for x in it["hist"] if x[0] != today] + [[today, int(p)]]
                it["hist"] = h[-90:]
        else:
            it["miss"] = it.get("miss", 0) + 1
        it["day"] = today
        n += 1
        time.sleep(2)
    D["updated"] = now
    json.dump(D, open(DEAL, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("deal", n, "tracked", len(I), err or "-")
    return err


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
        if not can_call():
            break
        for q, d in zip(part, res.get("data", [])):
            if d.get("shortenUrl"):
                links[q] = d["shortenUrl"]; made += 1
        time.sleep(1)
    S, serr = do_search(old, now)
    derr = deals(now)
    serr = (serr + " " + derr).strip()
    out = {"updated": now, "source": "쿠팡 파트너스 Open API", "links": links, "search": S, "error": (err + " " + serr).strip()}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("made", made, "total", len(links), "error", err or "-")


if __name__ == "__main__":
    main()
