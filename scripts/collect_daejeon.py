"""대전광역시 OK예약서비스(강좌·체험)에서 아이 대상 프로그램을 모아 data/daejeon.json 에 저장합니다.
목록: 접수대기·접수중·대기자 접수중 상태만. 상세 페이지에서 대상·접수 시각을 확인합니다(새 항목만)."""
import json, re, subprocess, time, urllib.parse
from datetime import datetime
from collect_library import KST

BASE = "https://www.daejeon.go.kr/okr2019/"
LISTS = [("edu", "eduRsvtList.do", "8101", "eduRsvtListType"), ("exp", "expRsvtList.do", "8201", "expRsvtListType")]
KID = re.compile(r"어린이|유아|영유아|아동|초등|키즈|가족|부모|엄마|아빠|자녀|아이|그림책|동화|놀이터|유치|어린이회관|어린이도서관|꼬마|주니어|청소년")
ADULT = re.compile(r"성인|어르신|시니어|노인|직장인|중급반|고급반|자격증|다이어트|폼롤러|요가|필라테스|은퇴|신중년|임산부|예비부부|학부모|반려|기관예약|단체")
KID_FCLT = re.compile(r"놀이터|어린이|119시민체험센터")


def curl(url, data=None):
    cmd = ["curl", "-sL", "-m", "40", "-A", "Mozilla/5.0 eodigalkka.github.io"]
    if data:
        cmd += ["-X", "POST", "--data", urllib.parse.urlencode(data)]
    return subprocess.run(cmd + [url], capture_output=True).stdout.decode("utf-8", "replace")


def txt(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def parse_rows(html):
    out = []
    for r in re.findall(r"<tr\s*>(.*?)</tr>", html, re.S):
        cells = {m.group(1): txt(m.group(2)) for m in re.finditer(r'data-cell-header="([^"]+)"[^>]*>(.*?)</td>', r, re.S)}
        a = re.search(r"moveToFcltInfoMngDetail\(([^)]*)\)", r)
        if not cells.get("예약명") or not a:
            continue
        cells["_args"] = [x.strip().strip("'") for x in a.group(1).split(",")]
        out.append(cells)
    return out


def ages_of(t):
    a = []
    if re.search(r"영유아|아기|0~3|만\s*[0-3]세", t): a.append("0")
    if re.search(r"유아|유치|[4-7]세|미취학", t): a.append("4")
    if re.search(r"초등|[1-6]학년|어린이", t): a.append("8")
    return sorted(set(a))


def use_period(s):
    """'2026-12-10 (목) (10:00 ~ 12:00)' / '2026-12-01 ~ 2026-12-31 (화,수,목)'"""
    d = re.findall(r"\d{4}-\d{2}-\d{2}", s)
    days = re.search(r"\(([월화수목금토일,]+)\)", s)
    tm = re.search(r"\((\d{1,2}:\d{2})\s*~\s*(\d{1,2}:\d{2})\)", s)
    t = ""
    if tm and not (tm.group(1) == "00:00" and tm.group(2) == "00:00"):
        t = tm.group(1) + " ~ " + tm.group(2)
    if days:
        t = (days.group(1) + " (" + t + ")") if t else days.group(1)
    return (d[0] if d else ""), (d[1] if len(d) > 1 else (d[0] if d else "")), t


DBG = []


def detail(kind, args):
    itecd, fclt, rsvt, dtl, mthd, stat, dgr, tab = (args + [""] * 8)[:8]
    page = "eduRsvtDtl.do" if kind == "edu" else "expRsvtDtl.do"
    html = curl(BASE + page, {"itecd": itecd, "fcltSeq": fclt, "rsvtSeq": rsvt, "rsvtUseDtlSeq": dtl,
                              "statCd": stat, "dgr": dgr, "tabNo": tab, "menuSeq": "8101" if kind == "edu" else "8201"})
    global DBG
    if len(DBG) < 2:
        DBG.append(html[:60000])
    t = txt(html)
    info = {}
    for key, lab in (("target", r"(?:교육|이용|모집|신청)?\s*대상"), ("reg", r"접수\s*기간"), ("place", r"(?:교육|이용)?\s*장소")):
        m = re.search(lab + r"\s*:?\s*(.{2,80}?)(?=\s(?:교육|이용|모집|접수|수강|장소|문의|정원|대상|비고)\S{0,6}\s|$)", t)
        if m:
            info[key] = m.group(1).strip()
    rt = re.findall(r"(\d{4}-\d{2}-\d{2})\s*(\d{1,2}:\d{2})", info.get("reg", ""))
    info["v"] = 1
    info["regTimes"] = rt
    return info, len(html)


def main():
    now = datetime.now(KST).replace(tzinfo=None)
    try:
        old = {x["id"]: x for x in json.load(open("data/daejeon.json", encoding="utf-8")).get("items", [])}
    except Exception:
        old = {}
    rows, log = [], {}
    for kind, page, menu, lt in LISTS:
        for stat in ("001", "002", "005"):
            for p in range(1, 21):
                html = curl(BASE + page, {"pageIdx": p, "menuSeq": menu, "rsvtUseStatTpcd": stat, lt: "text"})
                got = parse_rows(html)
                for g in got:
                    g["_kind"] = kind
                rows += got
                log[f"{kind}-{stat}"] = log.get(f"{kind}-{stat}", 0) + len(got)
                if len(got) < 10:
                    break
                time.sleep(0.3)
    items, seen, dbg = [], set(), 0
    for r in rows:
        a = r["_args"]
        rid = "dj" + a[2] + "-" + a[3]
        if rid in seen:
            continue
        seen.add(rid)
        title, fclt = r["예약명"], r.get("시설명", "")
        if ADULT.search(title):
            continue
        if ADULT.search(fclt) or not (KID.search(title) or KID_FCLT.search(fclt)):
            continue
        reg = re.findall(r"\d{4}-\d{2}-\d{2}", r.get("접수기간", ""))
        if not reg:
            continue
        s, e, tm = use_period(r.get("이용기간", ""))
        prev = old.get(rid, {})
        info = prev.get("_info") if prev.get("_info", {}).get("v") == 2 else None
        if info is None:
            try:
                info, n = detail(r["_kind"], a)
                if dbg < 3:
                    info["_len"] = n
                    dbg += 1
            except Exception as ex:
                info = {"err": str(ex)[:80]}
            time.sleep(0.3)
        rt = info.get("regTimes") or []
        rs = (rt[0][0] + " " + rt[0][1].zfill(5)) if rt else reg[0] + " 00:00"
        re_ = (rt[1][0] + " " + rt[1][1].zfill(5)) if len(rt) > 1 else (reg[-1] + " 23:59")
        fee = r.get("수강료", "")
        fee = "무료" if fee == "무료" else ("현장결제 (금액은 신청 페이지 확인)" if "현장" in fee else (fee + "원" if re.match(r"^[\d,]+$", fee) else fee))
        kw = urllib.parse.quote(title)
        target = info.get("target", "")
        items.append({
            "id": rid, "title": title, "lib": fclt, "state": r.get("접수상태", ""), "target": target,
            "ages": ages_of(title + " " + target), "seats": r.get("접수자/정원", ""),
            "regStart": rs, "regEnd": re_, "regTimeKnown": bool(rt), "start": s, "end": e, "time": tm,
            "place": info.get("place") or fclt, "fee": fee, "method": r.get("모집방법", ""), "kind": r["_kind"],
            "link": f"{BASE}{'eduRsvtList' if r['_kind'] == 'edu' else 'expRsvtList'}.do?menuSeq={'8101' if r['_kind'] == 'edu' else '8201'}&searchType=02&keyword={kw}",
            "firstSeen": prev.get("firstSeen") or now.strftime("%Y-%m-%d"), "_info": info,
        })
    items.sort(key=lambda x: (x["regStart"], x["title"]))
    log["kids"] = len(items)
    with open("data/daejeon.json", "w", encoding="utf-8") as f:
        json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "source": "대전광역시 OK예약서비스",
                   "sourceUrl": BASE + "index.do", "count": len(items), "log": log, "items": items}, f, ensure_ascii=False, indent=1)
    json.dump({"html": DBG}, open("data/daejeon_debug.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(log)


if __name__ == "__main__":
    main()
