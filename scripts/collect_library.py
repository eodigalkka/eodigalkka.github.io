"""청주시 시립도서관 프로그램 신청 목록에서 아이·가족 대상 프로그램을 모아 data/library.json 으로 저장합니다.
하루 한 번 GitHub Actions에서 실행됩니다. 공식 목록 페이지만 읽고, 신청은 원래 페이지로 연결합니다."""
import html, json, re, sys, time, urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://library.cheongju.go.kr/lib/front/"
LIST = BASE + "index.php?page={p}&g_page=community&m_page=community03"
UA = "Mozilla/5.0 (compatible; eodigalkka.github.io daily program calendar)"
KST = timezone(timedelta(hours=9))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def field(block, label):
    m = re.search(r"<strong>\s*" + label + r"\s*</strong>(.*?)</li>", block, re.S)
    return text(m.group(1)) if m else ""


def dt(s):
    s = s.strip()
    for f in ("%Y.%m.%d / %H:%M", "%Y.%m.%d"):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    return None


def ages(target):
    """대상 문구에서 나이 구간을 고릅니다. 0=0~3세, 4=4~7세, 8=초등."""
    out = set()
    if "초등" in target or "학년" in target:
        out.add("8")
    for n in re.findall(r"(\d+)\s*(?:~\s*\d+\s*)?세", target):
        n = int(n)
        out.add("0" if n <= 3 else "4" if n <= 7 else "8")
    for a, b in re.findall(r"(\d+)\s*~\s*(\d+)\s*세", target):
        for n in range(int(a), int(b) + 1):
            out.add("0" if n <= 3 else "4" if n <= 7 else "8")
    for n in re.findall(r"(\d+)\s*세\s*이상", target):
        n = int(n)
        if n <= 7:
            out.update({"4", "8"} if n >= 4 else {"0", "4", "8"})
    if "미취학" in target:
        out.update({"0", "4"})
    if not out and target.startswith("영유아"):
        out.update({"0", "4"})
    if not out and target.startswith("아동"):
        out.add("8")
    return sorted(out) or None


KIDWORDS = ("가족", "초등", "미취학", "유아", "어린이", "자녀", "부모")


def is_kid(target):
    if any(k in target for k in ("성인", "시니어", "어르신")) and not any(k in target for k in KIDWORDS):
        return False
    if target.startswith(("영유아", "아동")):
        return True
    return target.startswith("기타") and (any(k in target for k in KIDWORDS) or re.search(r"\d+\s*세", target) is not None)


def parse(page):
    items = []
    lst = page.split('class="use_lecture_list2', 1)
    if len(lst) < 2:
        return items
    for block in re.split(r'<div class="ull_num">', lst[1])[1:]:
        a = re.search(r'<div class="ui_title">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not a:
            continue
        target = field(block, "대 상")
        if not is_kid(target):
            continue
        reg = field(block, "접수기간").split("~")
        per = field(block, "수강기간").split("~")
        lib = re.search(r'class="ui_libnm">([^<]+)<', block)
        state = re.search(r'class="krds-btn [a-z]+ medium">([^<]+)<', block)
        href = html.unescape(a.group(1))
        items.append({
            "id": "lib" + (re.search(r"leCode=(\d+)", href) or re.search(r"(.*)", "x")).group(1),
            "title": text(a.group(2)),
            "lib": text(lib.group(1)) if lib else "",
            "state": text(state.group(1)) if state else "",
            "target": target,
            "ages": ages(target + " " + text(a.group(2))),
            "seats": field(block, "모집정원"),
            "regStart": reg[0].strip() if len(reg) == 2 else "",
            "regEnd": reg[1].strip() if len(reg) == 2 else "",
            "start": per[0].strip() if per else "",
            "end": per[-1].strip() if per else "",
            "time": field(block, "수강일시"),
            "place": field(block, "수강장소"),
            "link": BASE + href.lstrip("./"),
        })
    return items


FEE_RE = re.compile(r"(재료비|수강료|참가비|교육비|체험비)\s*[:：]?\s*(무료|없음|[\d,]+\s*원)")


def fee_of(page):
    """상세 페이지 본문에서 비용 문구를 찾습니다. 못 찾으면 빈 문자열."""
    seen = []
    for k, v in FEE_RE.findall(text(page)):
        h = f"{k} {v.replace(' ', '')}"
        if h not in seen:
            seen.append(h)
    return " · ".join(seen[:2])


def suspects(it):
    """목록 값 중 오타로 의심되는 것을 찾습니다."""
    out = []
    rs, re_, st = dt(it["regStart"]), dt(it["regEnd"]), dt(it["start"])
    if rs and re_ and rs > re_:
        out.append("접수 시작이 마감보다 늦음")
    if rs and re_ and (re_ - rs).days > 200:
        out.append("접수 기간이 200일 넘음")
    if rs and st and rs > st:
        out.append("접수 시작이 수업보다 늦음")
    if it["title"].count("[") != it["title"].count("]"):
        out.append("제목 괄호 짝이 안 맞음")
    return out


DATE_RE = re.compile(r"(20\d\d)\s*[.\-년]\s*(\d{1,2})\s*[.\-월]\s*(\d{1,2})")


def verify_and_fix(it, page_text):
    """상세 페이지(공식 원문)로 확인되는 경우에만 고칩니다. 고친 내용은 fixes에 근거와 함께 남깁니다."""
    fixes = []
    rs, re_ = dt(it["regStart"]), dt(it["regEnd"])
    if rs and re_ and (re_ - rs).days > 200 and rs.year < re_.year:
        found = {(int(y), int(m), int(d)) for y, m, d in DATE_RE.findall(page_text)}
        cand = (re_.year, rs.month, rs.day)
        if cand in found and (rs.year, rs.month, rs.day) not in found:
            new = it["regStart"].replace(str(rs.year), str(re_.year), 1)
            fixes.append({"field": "regStart", "from": it["regStart"], "to": new,
                          "why": "상세 안내에 " + f"{cand[0]}.{cand[1]:02d}.{cand[2]:02d}" + "로 적혀 있음"})
            it["regStart"] = new
    return fixes


def apply_overrides(items):
    """사람이 공식 출처로 확인한 수정(data/overrides.json)을 적용합니다."""
    try:
        ov = json.load(open("data/overrides.json", encoding="utf-8"))
    except Exception:
        return
    for it in items:
        o = ov.get(it["id"])
        if not o:
            continue
        for k, v in o.get("set", {}).items():
            it.setdefault("fixes", []).append({"field": k, "from": it.get(k, ""), "to": v, "why": o.get("why", "") + " (" + o.get("checked", "") + " 확인)"})
            it[k] = v


def main():
    first = get(LIST.format(p=1))
    if "WG_StartWebGate" in first or "webgate.js" in first:
        # 도서관 누리집이 접속 대기열(웹게이트)을 켠 상태: 우회하지 않고 지난 데이터를 그대로 둔다
        try:
            old = json.load(open("data/library.json", encoding="utf-8"))
        except Exception:
            old = {"items": []}
        old["gated"] = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
        with open("data/library.json", "w", encoding="utf-8") as f:
            json.dump(old, f, ensure_ascii=False, indent=1)
        print("도서관 누리집 접속 대기열 작동 중: 지난 데이터 유지", old.get("updated"))
        return
    m = re.search(r'class="red">\d+</strong>\s*/\s*(\d+)', first)
    pages = min(int(m.group(1)), 30) if m else 1
    found = parse(first)
    bad = []
    for p in range(2, pages + 1):
        time.sleep(1.5)
        h = get(LIST.format(p=p))
        rows = parse(h)
        if not rows or "WG_StartWebGate" in h:  # 중간에 대기열이 켜지거나 빈 쪽이 오면 한 번 더
            time.sleep(8)
            h = get(LIST.format(p=p))
            rows = parse(h)
        if not rows:
            bad.append(p)
        found += rows
    if bad:
        print("목록을 못 읽은 쪽:", bad, file=sys.stderr)
    today = datetime.now(KST).replace(tzinfo=None, hour=0, minute=0, second=0, microsecond=0)
    keep = []
    for it in found:
        end = dt(it["end"]) or dt(it["regEnd"])
        if end and end < today:
            continue
        keep.append(it)
    # 이번에 목록 일부를 못 읽어 빠진 프로그램은 36시간 동안 지난 정보로 유지 (갑자기 사라지는 것 방지)
    now_s = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    seen_ids = {it["id"] for it in keep}
    for it in keep:
        it["lastSeen"] = now_s
    try:
        for x in json.load(open("data/library.json", encoding="utf-8")).get("items", []):
            if x["id"] in seen_ids:
                continue
            end = dt(x.get("end", "")) or dt(x.get("regEnd", ""))
            ls = x.get("lastSeen") or ""
            if end and end >= today and ls and datetime.strptime(ls, "%Y-%m-%d %H:%M") > datetime.strptime(now_s, "%Y-%m-%d %H:%M") - timedelta(hours=36):
                keep.append(x)
    except Exception as e:
        print("carry fail", e, file=sys.stderr)
    try:
        prev_fee = {x["id"]: x.get("fee", "") for x in json.load(open("data/library.json", encoding="utf-8")).get("items", []) if "fee" in x}
    except Exception:
        prev_fee = {}
    for it in keep:
        if it["id"] in prev_fee:  # 비용은 잘 안 바뀌어서 처음 볼 때만 상세 페이지를 읽음
            it["fee"] = prev_fee[it["id"]]
            continue
        try:
            time.sleep(1.0)
            it["fee"] = fee_of(get(it["link"]))
        except Exception as e:  # 상세 페이지 하나가 실패해도 전체는 계속
            it["fee"] = ""
            print("fee fail", it["id"], e, file=sys.stderr)
    try:
        prev = {x["id"]: x.get("firstSeen", "2026-12-01") for x in json.load(open("data/library.json", encoding="utf-8")).get("items", [])}
    except Exception:
        prev = None
    stamp = datetime.now(KST).strftime("%Y-%m-%d")
    for it in keep:
        it["firstSeen"] = (prev.get(it["id"], stamp) if prev is not None else "2026-12-01")
    review = []
    for it in keep:
        sus = suspects(it)
        if not sus:
            continue
        try:
            time.sleep(1.0)
            fx = verify_and_fix(it, text(get(it["link"])))
        except Exception as e:
            fx = []
            print("verify fail", it["id"], e, file=sys.stderr)
        if fx:
            it["fixes"] = fx
        left = suspects(it)
        if left:
            review.append({"id": it["id"], "title": it["title"], "issues": left, "link": it["link"]})
    apply_overrides(keep)
    with open("data/review.json", "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.now(KST).strftime("%Y-%m-%d %H:%M"), "items": review}, f, ensure_ascii=False, indent=1)
    keep.sort(key=lambda x: x["regStart"])
    out = {
        "updated": datetime.now(KST).strftime("%Y-%m-%d %H:%M"),
        "source": "청주시 시립도서관 프로그램 신청",
        "sourceUrl": BASE + "index.php?g_page=community&m_page=community03",
        "count": len(keep),
        "items": keep,
    }
    if not keep and not found:
        print("목록을 하나도 읽지 못했습니다. 페이지 구조가 바뀌었을 수 있어요.", file=sys.stderr)
        sys.exit(1)
    with open("data/library.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"pages={pages} found={len(found)} kept={len(keep)}")


if __name__ == "__main__":
    main()
