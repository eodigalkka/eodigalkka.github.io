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
    "baby": ["신생아 기저귀", "밴드형 기저귀", "팬티형 기저귀", "하기스 기저귀", "팸퍼스 기저귀", "보솜이 기저귀", "마미포코 기저귀",
             "아기 물티슈", "엠보싱 아기물티슈", "캡형 물티슈", "분유", "산양분유", "액상분유", "젖병", "젖꼭지",
             "젖병세정제", "유아세제", "유아 섬유유연제", "아기 로션", "아기 바디워시", "유아 샴푸", "아기 선크림",
             "이유식 용기", "아기 떡뻥", "유아 치약", "아기 손톱깎이", "턱받이", "아기 수유패드", "모유저장팩", "유아 비타민"],
    "life": ["생수 2L", "생수 500ml", "두루마리 휴지", "키친타월", "미용티슈", "세탁세제 액체", "캡슐세제", "섬유유연제",
             "주방세제", "식기세척기 세제", "샴푸", "린스 트리트먼트", "바디워시", "치약", "칫솔", "손세정제",
             "물티슈 대용량", "지퍼백", "위생장갑", "종량제 쓰레기봉투", "랩", "알카라인 건전지", "생리대", "면도기",
             "섬유탈취제", "제습제", "핫팩", "즉석밥", "라면", "커피믹스", "캡슐커피", "견과류 하루견과", "계란", "우유 멸균",
             "탄산수", "주방 수세미", "화장실 세정제", "곰팡이 제거제", "방향제", "고무장갑"],
    "pet": ["강아지 사료", "소형견 사료", "퍼피 사료", "고양이 사료", "키튼 사료", "고양이 습식캔", "츄르", "강아지 간식",
            "강아지 덴탈껌", "강아지 배변패드", "두부모래", "벤토나이트 모래", "고양이 스크래쳐", "강아지 샴푸",
            "고양이 장난감", "강아지 영양제", "고양이 영양제", "강아지 하네스", "펫 물티슈", "고양이 화장실"],
}
TRACK_PER_RUN = 7


def yymmdd(now):
    return int(now[2:4] + now[5:7] + now[8:10])


def deals(now):
    try:
        D = json.load(open(DEAL, encoding="utf-8"))
        if "kw" not in D:
            D = {}
    except Exception:
        D = {}
    K, P = D.setdefault("kw", {}), D.setdefault("p", {})
    gift = sorted(set(re.findall(r'data-q="([^"]+)"', open("gift/index.html", encoding="utf-8").read())))
    # 분야를 번갈아 가며(육아→생활→반려→선물) 채워서 모든 칸이 빨리 차게
    groups = [[(c, k) for k in TRACK[c]] for c in TRACK] + [[("gift", k) for k in gift]]
    want = [g[i] for i in range(max(len(g) for g in groups)) for g in groups if i < len(g)]
    keys = {f"{c}|{k}" for c, k in want}
    for key in list(K):
        if key not in keys:
            del K[key]
    today = yymmdd(now)
    todo = [(c, k) for c, k in want if K.get(f"{c}|{k}", {}).get("d") != today]
    order = {ck: i for i, ck in enumerate(want)}
    todo.sort(key=lambda ck: (K.get(f"{ck[0]}|{ck[1]}", {}).get("d", 0), order[ck]))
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
        ids = []
        for d in rows:
            pid = str(d.get("productId") or "")
            pr = d.get("productPrice")
            if not pid or not pr:
                continue
            ids.append(pid)
            it = P.setdefault(pid, {"c": c, "k": k, "h": []})
            it.update({"n": d.get("productName", ""), "i": d.get("productImage", ""), "u": d.get("productUrl", ""),
                       "r": 1 if d.get("isRocket") else 0, "s": today})
            if it.get("c") == "gift" and c != "gift":
                it["c"], it["k"] = c, k
            h = [x for x in it["h"] if x[0] != today] + [[today, int(pr)]]
            it["h"] = h[-60:]
        K[f"{c}|{k}"] = {"d": today, "ids": ids}
        n += 1
        time.sleep(2)
    # 3주 넘게 안 보인 상품은 정리
    td = datetime.strptime(str(today), "%y%m%d")
    for pid in list(P):
        try:
            if (td - datetime.strptime(str(P[pid].get("s", today)), "%y%m%d")).days > 21:
                del P[pid]
        except Exception:
            pass
    D["updated"] = now
    json.dump(D, open(DEAL, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("deal", n, "keywords", len(K), "products", len(P), err or "-")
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
