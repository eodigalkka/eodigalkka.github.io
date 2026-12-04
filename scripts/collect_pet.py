"""청주댕냥: 반려동물 공공데이터 수집
- 구조동물(국가동물보호정보시스템)  → data/pet_rescue.json  (3시간마다)
- 동물병원·위탁관리(호텔/유치원)·전시업(애견/고양이 카페) 인허가(행정안전부) → data/pet_biz.json (하루 1번)
- 반려동물 동반여행(한국관광공사) → data/pet_tour.json (하루 1번)
처음에는 주소·응답 형식이 확실하지 않아 data/pet_probe.json 에 진단 결과를 남깁니다.
인증키는 DATA_GO_KR_KEY(…KEY2~4)에서 읽고, 되는 키를 찾아 씁니다."""
import json, os, re, time, urllib.parse, urllib.request
from datetime import datetime, timedelta
from collect_library import KST

KEYS = [k for k in (os.environ.get(n, "").strip() for n in ("DATA_GO_KR_KEY", "DATA_GO_KR_KEY2", "DATA_GO_KR_KEY3", "DATA_GO_KR_KEY4")) if k]
NOW = datetime.now(KST).replace(tzinfo=None)
PROBE = {"time": NOW.strftime("%Y-%m-%d %H:%M"), "steps": []}


def log(**kw):
    PROBE["steps"].append(kw)
    print(json.dumps(kw, ensure_ascii=False)[:400])


def fetch(url, params, key):
    q = dict(params)
    q["serviceKey"] = key
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "eodigalkka.github.io"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read().decode("utf-8", "replace")
            st = r.status
    except urllib.error.HTTPError as e:
        raw, st = e.read().decode("utf-8", "replace"), e.code
    except Exception as e:  # 네트워크
        return None, "ERR " + str(e)[:150]
    try:
        return json.loads(raw), st
    except Exception:
        return None, f"{st} NOTJSON {raw[:200]}"


def items_of(js):
    """응답 안에서 dict 목록(실제 항목)을 찾아 돌려줍니다."""
    best = []
    def walk(x):
        nonlocal best
        if isinstance(x, list):
            if x and all(isinstance(i, dict) for i in x) and len(x) > len(best):
                best = x
            for i in x:
                walk(i)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k in ("item", "items") and isinstance(v, dict) and len(best) == 0:
                    best = [v]
                walk(v)
    walk(js)
    return best


def total_of(js):
    m = re.search(r'"total[Cc]ount"\s*:\s*"?(\d+)', json.dumps(js))
    return int(m.group(1)) if m else None


def err_of(js):
    s = json.dumps(js, ensure_ascii=False)
    m = re.search(r'"(?:resultCode|returnReasonCode|code)"\s*:\s*"?([A-Z0-9_]+)', s)
    code = m.group(1) if m else ""
    if code and code not in ("00", "0", "000", "INFO-000", "NORMAL_CODE"):
        m2 = re.search(r'"(?:resultMsg|returnAuthMsg|message)"\s*:\s*"([^"]+)', s)
        return code + " " + (m2.group(1) if m2 else "")
    return ""


GOOD_KEY = {}


def call(tag, url, params):
    """되는 키를 찾아 호출. (json, None) 또는 (None, 오류)"""
    keys = [GOOD_KEY[tag]] if tag in GOOD_KEY else KEYS
    last = ""
    for i, k in enumerate(keys):
        js, st = fetch(url, params, k)
        if js is None:
            last = str(st)
            if "Unauthorized" in last or "401" in last or "403" in last or "SERVICE_KEY" in last or "PERMISSION" in last:
                continue
            return None, last
        e = err_of(js)
        if e and ("KEY" in e or "PERMISSION" in e or "등록되지" in e or "30" == e[:2] or "20" == e[:2]):
            last = e
            continue
        GOOD_KEY[tag] = k
        return js, (e or None)
    return None, last or "키 없음"


def old(path, hours):
    try:
        d = json.load(open(path, encoding="utf-8"))
        if NOW - datetime.strptime(d.get("updated", ""), "%Y-%m-%d %H:%M") < timedelta(hours=hours):
            return d
    except Exception:
        pass
    return None


def save(path, obj):
    obj["updated"] = NOW.strftime("%Y-%m-%d %H:%M")
    json.dump(obj, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


def g(d, *names):
    for n in names:
        v = d.get(n)
        if v not in (None, "", " "):
            return str(v).strip()
    return ""


# ---------------- 구조동물 ----------------
RES = "https://apis.data.go.kr/1543061/abandonmentPublicService_v2/"


def rescue():
    if old("data/pet_rescue.json", 2.5):
        print("구조동물: 최근에 수집함")
        return
    js, e = call("res", RES + "sido_v2", {"_type": "json", "numOfRows": 100, "pageNo": 1})
    sido = items_of(js) if js else []
    log(step="rescue-sido", err=e, n=len(sido), sample=sido[:1])
    code = next((g(s, "orgCd", "orgcd") for s in sido if "충청북도" in g(s, "orgdownNm", "orgNm")), "") or "4330000"
    rows, page = [], 1
    while page <= 5:
        js, e = call("res", RES + "abandonmentPublic_v2", {"_type": "json", "upr_cd": code, "numOfRows": 1000, "pageNo": page,
                                                         "bgnde": (NOW - timedelta(days=40)).strftime("%Y%m%d"), "endde": NOW.strftime("%Y%m%d")})
        it = items_of(js) if js else []
        if page == 1:
            log(step="rescue-list", err=e, code=code, total=total_of(js) if js else None, keys=list(it[0].keys()) if it else [], sample=it[:1])
        rows += it
        if not it or len(it) < 1000:
            break
        page += 1
    out = []
    for r in rows:
        st = g(r, "processState")
        if st and not (st.startswith("보호") or st.startswith("공고")):
            continue
        where = g(r, "orgNm") + " " + g(r, "careAddr") + " " + g(r, "careNm")
        out.append({
            "id": g(r, "desertionNo"), "cj": "청주" in where,
            "up": g(r, "upKindNm") or ("개" if "[개]" in g(r, "kindCd") else ("고양이" if "고양이" in g(r, "kindCd") else "")),
            "kind": g(r, "kindNm", "kindFullNm", "kindCd"), "color": g(r, "colorCd"), "age": g(r, "age"), "kg": g(r, "weight"),
            "sex": g(r, "sexCd"), "neu": g(r, "neuterYn"), "mark": g(r, "specialMark"), "place": g(r, "happenPlace"),
            "date": g(r, "happenDt"), "ns": g(r, "noticeSdt"), "ne": g(r, "noticeEdt"), "state": st,
            "img": g(r, "popfile1", "filename"), "img2": g(r, "popfile2"), "care": g(r, "careNm"), "tel": g(r, "careTel"),
            "caddr": g(r, "careAddr"), "org": g(r, "orgNm"), "notice": g(r, "noticeNo"),
        })
    out.sort(key=lambda x: (not x["cj"], x["date"]), reverse=False)
    out.sort(key=lambda x: x["date"], reverse=True)
    if rows:
        save("data/pet_rescue.json", {"items": out})
    print("구조동물", len(rows), "→", len(out), "청주", sum(1 for x in out if x["cj"]))


# ---------------- 전국 구조동물 (시도별 파일) ----------------
SIDO_FALLBACK = [("6110000", "서울특별시"), ("6260000", "부산광역시"), ("6270000", "대구광역시"), ("6280000", "인천광역시"),
                 ("6290000", "광주광역시"), ("5690000", "세종특별자치시"), ("6300000", "대전광역시"), ("6310000", "울산광역시"),
                 ("6410000", "경기도"), ("6530000", "강원특별자치도"), ("6430000", "충청북도"), ("6440000", "충청남도"),
                 ("6540000", "전북특별자치도"), ("6460000", "전라남도"), ("6470000", "경상북도"), ("6480000", "경상남도"),
                 ("6500000", "제주특별자치도")]


def slim(r):
    return {
        "id": g(r, "desertionNo"),
        "up": g(r, "upKindNm") or ("개" if "[개]" in g(r, "kindCd") else ("고양이" if "고양이" in g(r, "kindCd") else "")),
        "kind": g(r, "kindNm", "kindFullNm", "kindCd"), "color": g(r, "colorCd"), "age": g(r, "age"), "kg": g(r, "weight"),
        "sex": g(r, "sexCd"), "neu": g(r, "neuterYn"), "mark": g(r, "specialMark")[:80], "place": g(r, "happenPlace"),
        "date": g(r, "happenDt"), "ne": g(r, "noticeEdt"), "img": g(r, "popfile1", "filename"),
        "care": g(r, "careNm"), "tel": g(r, "careTel"), "caddr": g(r, "careAddr"), "org": g(r, "orgNm"),
    }


def rescue_nation():
    """전국 보호 중인 아이(최근 30일 발견)를 시도별로 data/rescue/<코드>.json 에 나눠 저장 (6시간마다)."""
    if old("data/rescue/index.json", 6):
        print("전국 구조동물: 최근에 수집함")
        return
    os.makedirs("data/rescue", exist_ok=True)
    js, e = call("res", RES + "sido_v2", {"_type": "json", "numOfRows": 100, "pageNo": 1})
    sido = [(g(s, "orgCd", "orgcd"), g(s, "orgdownNm", "orgNm")) for s in (items_of(js) if js else [])]
    sido = [x for x in sido if x[0] and x[1]] or SIDO_FALLBACK
    idx = []
    for code, name in sido:
        rows, page = [], 1
        while page <= 10:
            js, e = call("res", RES + "abandonmentPublic_v2", {"_type": "json", "upr_cd": code, "numOfRows": 1000, "pageNo": page,
                                                             "bgnde": (NOW - timedelta(days=30)).strftime("%Y%m%d"), "endde": NOW.strftime("%Y%m%d")})
            it = items_of(js) if js else []
            if e and not it:
                log(step="nation-fail", code=code, err=e)
            rows += it
            if len(it) < 1000:
                break
            page += 1
            time.sleep(0.3)
        out = [slim(r) for r in rows if (g(r, "processState") or "보호").startswith(("보호", "공고"))]
        out.sort(key=lambda x: x["date"], reverse=True)
        if rows:
            save(f"data/rescue/{code}.json", {"name": name, "items": out})
        elif os.path.exists(f"data/rescue/{code}.json"):
            out = json.load(open(f"data/rescue/{code}.json", encoding="utf-8")).get("items", [])
        idx.append({"code": code, "name": name, "n": len(out)})
        time.sleep(0.3)
    if any(x["n"] for x in idx):
        save("data/rescue/index.json", {"sido": idx, "total": sum(x["n"] for x in idx)})
    print("전국 구조동물", sum(x["n"] for x in idx), "마리,", len(idx), "개 시도")


# ---------------- 인허가(행정안전부) ----------------
MOIS = "https://apis.data.go.kr/1741000/"
SERVICES = {
    "hospital": ["animal_hospitals"],
    "boarding": ["pet_boarding", "animal_boarding", "animal_trust", "pet_trust", "animal_commission", "pet_commission",
                 "animal_entrust", "pet_entrust", "animal_consign", "pet_consign", "animal_daycare", "pet_daycare",
                 "animal_keeping", "pet_keeping", "pet_sitting", "animal_lodging", "pet_lodging", "animal_care_service",
                 "animal_consignment_care", "pet_consignment_management", "animal_custodial", "animal_foster"],
    "cafe": ["animal_exhibition"],
}


def tm_to_wgs(x, y):
    try:
        from pyproj import Transformer
        t = tm_to_wgs.t if hasattr(tm_to_wgs, "t") else Transformer.from_crs("EPSG:5174", "EPSG:4326", always_xy=True)
        tm_to_wgs.t = t
        lon, lat = t.transform(float(x), float(y))
        if 35 < lat < 38 and 126 < lon < 129:
            return round(lat, 6), round(lon, 6)
    except Exception:
        pass
    return None, None


def mois(kind):
    found = None
    base = {"pageNo": 1, "numOfRows": 100, "returnType": "json", "cond[ROAD_NM_ADDR::LIKE]": "청주"}
    for nm in SERVICES[kind]:
        for suf in ("/info",):
            js, e = call("mois", MOIS + nm + suf, base)
            it = items_of(js) if js else []
            log(step="mois-" + kind, path=nm + suf, err=e, total=total_of(js) if js else None, n=len(it),
                keys=list(it[0].keys()) if it else [], sample=it[:1], raw=None if js else None)
            if it:
                found = nm + suf
                break
            if e and e.startswith("30"):
                log(step="mois-" + kind, note="주소 확인됨, 활용신청 필요", path=nm + suf)
                return None
        if found:
            break
    if not found:
        return None
    rows, page = [], 1
    while page <= 20:
        js, e = call("mois", MOIS + found, dict(base, pageNo=page))
        it = items_of(js) if js else []
        rows += it
        tot = total_of(js) if js else 0
        if not it or (tot and len(rows) >= tot):
            break
        page += 1
        time.sleep(0.3)
    out = []
    for r in rows:
        addr = g(r, "ROAD_NM_ADDR", "RDNWHLADDR", "LOTNO_ADDR", "SITEWHLADDR")
        if "청주" not in addr and "청주" not in g(r, "LOTNO_ADDR"):
            continue
        st = g(r, "SALS_STTS_NM", "TRDSTATENM", "DTL_SALS_STTS_NM", "SALS_STTS_CD")
        if st and not (st.startswith("영업") or st in ("01", "1", "정상")):
            continue
        x, y = g(r, "CRD_INFO_X", "X", "XCRD", "CRDNT_X"), g(r, "CRD_INFO_Y", "Y", "YCRD", "CRDNT_Y")
        lat, lon = tm_to_wgs(x, y) if x and y else (None, None)
        gu = next((s for s in ("상당구", "서원구", "흥덕구", "청원구") if s in addr), "")
        out.append({"name": g(r, "BPLC_NM", "BPLCNM"), "addr": addr, "tel": g(r, "TELNO", "SITETEL", "TEL"),
                    "gu": gu, "lat": lat, "lon": lon, "since": g(r, "LCPMT_YMD", "APVPERMYMD")[:8]})
    out.sort(key=lambda x: x["name"])
    return out


# ---------------- 반려동물 동반여행 ----------------
TOUR = ["https://apis.data.go.kr/B551011/KorPetTourService2/areaBasedList2"]
CT = {"12": "관광지", "14": "문화시설", "15": "축제·행사", "25": "여행코스", "28": "레포츠", "32": "숙박", "38": "쇼핑", "39": "음식점·카페"}


def tour():
    for u in TOUR:
        p = {"MobileOS": "ETC", "MobileApp": "eodigalkka", "_type": "json", "areaCode": 33, "numOfRows": 300, "pageNo": 1, "arrange": "C"}
        js, e = call("tour", u, p)
        it = items_of(js) if js else []
        log(step="tour", url=u, err=e, total=total_of(js) if js else None, n=len(it), keys=list(it[0].keys()) if it else [], sample=it[:1])
        if it:
            out = []
            for r in it:
                a = g(r, "addr1") + " " + g(r, "addr2")
                out.append({"id": g(r, "contentid"), "name": g(r, "title"), "addr": a.strip(), "type": CT.get(g(r, "contenttypeid"), "기타"),
                            "img": g(r, "firstimage", "firstimage2"), "tel": g(r, "tel"), "cj": "청주" in a,
                            "lat": float(g(r, "mapy") or 0) or None, "lon": float(g(r, "mapx") or 0) or None})
            return out
    return None


def imgcheck():
    try:
        out = json.load(open("data/pet_rescue.json", encoding="utf-8"))["items"]
        u = next(x["img"] for x in out if x["img"]).replace("http:", "https:", 1)
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
            log(step="rescue-img-https", ok=r.status, type=r.headers.get("Content-Type"), url=u)
    except Exception as e:
        log(step="rescue-img-https", ok=False, err=str(e)[:200])


def main():
    if not KEYS:
        print("인증키 없음: 건너뜀")
        return
    try:
        rescue()
    except Exception as e:
        log(step="rescue-fail", err=str(e)[:300])
    try:
        rescue_nation()
    except Exception as e:
        log(step="nation-fail", err=str(e)[:300])
    imgcheck()
    if not old("data/pet_biz.json", 20):
        biz = {}
        for k in SERVICES:
            try:
                r = mois(k)
            except Exception as e:
                log(step="mois-fail", kind=k, err=str(e)[:300])
                r = None
            if r is not None:
                biz[k] = r
        prev = {}
        try:
            prev = json.load(open("data/pet_biz.json", encoding="utf-8"))
        except Exception:
            pass
        if biz:
            for k in SERVICES:
                biz.setdefault(k, prev.get(k, []))
            save("data/pet_biz.json", biz)
        print("인허가", {k: len(v) for k, v in biz.items() if isinstance(v, list)})
    if not old("data/pet_tour.json", 20):
        try:
            t = tour()
        except Exception as e:
            log(step="tour-fail", err=str(e)[:300])
            t = None
        if t is not None:
            save("data/pet_tour.json", {"items": t})
    if PROBE["steps"]:
        json.dump(PROBE, open("data/pet_probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
