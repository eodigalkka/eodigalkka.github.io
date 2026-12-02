"""청주 소아청소년과 진료시간 수집.
- 건강보험심사평가원 병원정보서비스: 소아청소년과(진료과목 코드 11)를 신고한 충북 의료기관 목록
- 국립중앙의료원 전국 병·의원 찾기 서비스: 청주시 병·의원의 요일별 진료시간
두 출처를 전화번호(우선) 또는 기관명+구로 맞춘 곳만 data/clinic.json 에 저장합니다.
인증키: 국립중앙의료원=DATA_GO_KR_KEY2, 심평원=DATA_GO_KR_KEY3 (없으면 DATA_GO_KR_KEY)."""
import json, os, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from collect_library import KST

BASE = os.environ.get("DATA_GO_KR_KEY", "").strip()
KEY_NMC = os.environ.get("DATA_GO_KR_KEY2", "").strip() or BASE
KEY_HIRA = os.environ.get("DATA_GO_KR_KEY3", "").strip() or BASE
KEY = KEY_NMC or KEY_HIRA
NMC = "https://apis.data.go.kr/B552657/HsptlAsembySearchService/getHsptlMdcncListInfoInqire"
HIRA = "https://apis.data.go.kr/B551182/hospInfoServicev2/getHospBasisList"
GUS = ("상당구", "서원구", "흥덕구", "청원구")


def call(url, **p):
    p["serviceKey"] = KEY_NMC if "B552657" in url else KEY_HIRA
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(p), headers={"User-Agent": "eodigalkka.github.io"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        raise RuntimeError("XML 아님: " + raw[:300].decode("utf-8", "replace"))
    code = t(root, ".//resultCode")
    if code and code not in ("00", "0"):
        raise RuntimeError("API 오류 " + code + " " + t(root, ".//resultMsg"))
    return root


def t(el, tag):
    x = el.find(tag)
    return (x.text or "").strip() if x is not None and x.text else ""


def pages(url, **p):
    rows, page = [], 1
    while page <= 20:
        root = call(url, pageNo=page, numOfRows=500, **p)
        items = root.findall(".//item")
        rows += items
        total = int(t(root, ".//totalCount") or 0)
        print(url.rsplit("/", 2)[-2], p, "page", page, "items", len(items), "total", total)
        if len(rows) >= total or not items:
            break
        page += 1
        time.sleep(0.4)
    return rows


def digits(s):
    return re.sub(r"\D", "", s or "")


def norm(s):
    return re.sub(r"[\s()（）·.]", "", s or "")


def hhmm(s):
    s = s.zfill(4) if s else ""
    return s[:2] + ":" + s[2:] if len(s) == 4 else ""


def gu_of(addr):
    return next((g for g in GUS if g in addr), "")


def main():
    if not KEY:
        print("DATA_GO_KR_KEY 없음: 소아과 수집을 건너뜁니다.")
        return
    now = datetime.now(KST).replace(tzinfo=None)
    try:
        old = json.load(open("data/clinic.json", encoding="utf-8"))
        if old.get("count") and now - datetime.strptime(old.get("updated", ""), "%Y-%m-%d %H:%M") < timedelta(hours=20):
            print("오늘 이미 수집함: 건너뜀")
            return
    except Exception:
        pass
    log = {}
    # 1) 심평원: 소아청소년과 신고 기관 (충북 sidoCd=330000), 청주만
    hira, nmc = [], []
    for url in (HIRA, HIRA.replace("hospInfoServicev2", "hospInfoService")):
        try:
            hira = [h for h in pages(url, sidoCd="330000", dgsbjtCd="11") if "청주" in t(h, "addr")]
            log["hira_url"] = url
            break
        except Exception as e:
            log.setdefault("errors", []).append(url.rsplit("/", 2)[-2] + ": " + str(e)[:200])
    log["hira_cheongju"] = len(hira)
    # 2) 국립중앙의료원: 청주시 병·의원 진료시간
    try:
        nmc = [n for n in pages(NMC, Q0="충청북도", Q1="청주시") if "청주" in t(n, "dutyAddr")]
    except Exception as e:
        log.setdefault("errors", []).append("NMC: " + str(e)[:200])
    log["nmc_cheongju"] = len(nmc)
    if not hira or not nmc:
        json.dump({"updated": "", "count": 0, "log": log, "items": []}, open("data/clinic.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("수집 실패:", log)
        return
    by_tel, by_name = {}, {}
    for n in nmc:
        if digits(t(n, "dutyTel1")):
            by_tel.setdefault(digits(t(n, "dutyTel1")), []).append(n)
        by_name[(norm(t(n, "dutyName")), gu_of(t(n, "dutyAddr")))] = n
    out, miss = [], []
    for h in hira:
        name, addr = t(h, "yadmNm"), t(h, "addr")
        n = by_name.get((norm(name), gu_of(addr)))
        if n is None:
            cands = by_tel.get(digits(t(h, "telno")), [])
            n = cands[0] if len(cands) == 1 else None
        if n is None:
            miss.append(name)
            continue
        hours = []
        for i in range(1, 9):
            s, c = t(n, f"dutyTime{i}s"), t(n, f"dutyTime{i}c")
            hours.append([hhmm(s), hhmm(c)] if s and c else None)
        if not any(hours):
            miss.append(name + "(시간 없음)")
            continue
        late = any(x and x[1] >= "20:00" for x in hours[:5])
        out.append({
            "id": t(n, "hpid"), "name": name, "kind": t(h, "clCdNm"), "addr": addr, "gu": gu_of(addr),
            "tel": t(n, "dutyTel1") or t(h, "telno"),
            "ped": bool(re.search(r"소아|아동|어린이|키즈", name)),
            "drs": int(t(h, "drTotCnt") or 0),
            "hours": hours, "late": late, "sat": hours[5] is not None,
            "sun": hours[6] is not None, "hol": hours[7] is not None,
        })
    out.sort(key=lambda x: (not x["ped"], x["gu"], x["name"]))
    log["matched"], log["unmatched"] = len(out), miss
    with open("data/clinic.json", "w", encoding="utf-8") as f:
        json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"),
                   "source": "건강보험심사평가원 병원정보서비스(진료과목) + 국립중앙의료원 전국 병·의원 찾기 서비스(진료시간)",
                   "count": len(out), "log": log, "items": out}, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in log.items() if k != "unmatched"}, ensure_ascii=False), "미매칭", len(miss))


if __name__ == "__main__":
    main()
