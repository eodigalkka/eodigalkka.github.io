"""청주시 통합예약시스템(관광·체험, 기타)에서 아이·가족이 개인으로 신청할 수 있는 체험을 모아 data/ticket.json 으로 저장합니다."""
import json, re, subprocess, sys, time
from datetime import datetime
from collect_library import UA, text, ages, KST


def get(url):
    """이 사이트는 파이썬 SSL과 맞지 않아 curl로 읽습니다. 실패하면 두 번 더 시도."""
    for n in range(3):
        r = subprocess.run(["curl", "-sS", "-L", "--connect-timeout", "20", "--max-time", "60", "-A", UA, url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout.decode("utf-8", "replace")
        time.sleep(10 * (n + 1))
    raise RuntimeError("curl 실패: " + url + " " + r.stderr.decode(errors='replace')[:200])

def flat(h):
    h = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</div>|</td>|</th>", "\n", h)
    t = re.sub(r"<[^>]+>", " ", h).replace("&nbsp;", " ").replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&")
    return "\n".join(l for l in (re.sub(r"[ \t]+", " ", x).strip() for x in t.split("\n")) if l)


def detail(h):
    """상세 페이지의 '상세내용'(운영시간·이용대상·운영방법·이용인원)과 꼭 챙길 것, 달력의 예약마감 날짜."""
    t = flat(h)
    out = {}
    a = t.find("상세내용", t.find("첨부파일"))
    b = t.find("위치안내", a)
    body = t[a:b] if a >= 0 and b > a else ""
    info = []
    for line in body.split("\n"):
        m = re.match(r"^[-·∙]\s*([^:：]{2,8}?)\s*[:：]\s*(.+)$", line)
        if m and m.group(1).strip() not in ("유의사항",):
            info.append([m.group(1).strip(), m.group(2).strip()])
        elif info and re.match(r"^(주말|평일|공휴일|토요일|일요일|※)", line) and len(line) < 80:
            info[-1][1] += " / " + line.lstrip("※ ").strip()
    if info:
        out["info"] = info[:6]
    must = []
    for line in t[a:].split("\n")[:120]:
        if re.search(r"양말|신청서|음식|복장|지참|준비물", line) and len(line) < 120:
            line = re.sub(r"^[∘·\-※\s]+", "", re.sub(r"^유의사항\s*-\s*", "", line))
            if line not in must:
                must.append(line)
    if must:
        out["must"] = must[:3]
    cal = t[t.find("이전달 달력 보기"):] if "이전달 달력 보기" in t else ""
    full = [int(d) for d in re.findall(r"(?:^|\n)(\d{1,2})\s+예약마감", cal)]
    if full:
        out["fullDays"] = full
    return out


BASE = "https://ticket.cheongju.go.kr/www/"
LIST = BASE + "selectExprnWebList.do?pageUnit=50&searchCnd=all&key={key}&viewMode=list&pageIndex={p}"
KEYS = ["8", "62"]  # 관광·체험(전체), 기타
KID = ("아동", "유아", "영유아", "초등", "어린이", "가족")


def ages_t(target, title):
    out = set(ages(title) or [])
    for tok, g in (("영유아", "04"), ("유아", "4"), ("아동", "48"), ("초등", "8"), ("가족", "048")):
        if tok in target:
            out.update(g)
    return sorted(out) or None


def cell(row, label):
    m = re.search(r'<span class="mobile-th">' + label + r'</span>(.*?)</td>', row, re.S)
    return text(m.group(1)) if m else ""


def parse(page, key):
    out = []
    for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
        a = re.search(r'href="\./(selectExprnWebView\.do\?exprnNo=(\d+))', row)
        t = re.search(r'class="tableProgramTitle">(.*?)</span>', row, re.S)
        if not a or not t:
            continue
        title = text(t.group(1))
        date = re.search(r'<span class="date">(.*?)</span>', row, re.S)
        tm = re.search(r'<span class="time">(.*?)</span>', row, re.S)
        place = re.search(r'<span class="place">(.*?)</span>', row, re.S)
        per = text(date.group(1)).split("~") if date else []
        reg = cell(row, "접수기간").split("~")
        target = re.sub(r"\s*\|\s*", "·", cell(row, "대상"))
        state = re.search(r'class="stateType[^"]*">([^<]+)<', row)
        out.append({
            "id": "tk" + a.group(2),
            "title": title,
            "lib": text(place.group(1)) if place else "",
            "state": text(state.group(1)) if state else "",
            "target": target,
            "ages": ages_t(target, title),
            "seats": cell(row, "신청/정원"),
            "regStart": reg[0].strip() if len(reg) == 2 else "",
            "regEnd": reg[1].strip() if len(reg) == 2 else "",
            "start": per[0].strip() if per else "",
            "end": per[-1].strip() if per else "",
            "time": re.sub(r"\s+", " ", text(tm.group(1))) if tm else "",
            "place": text(place.group(1)) if place else "",
            "fee": cell(row, "이용요금"),
            "link": BASE + "selectExprnWebView.do?exprnNo=" + a.group(2) + "&key=" + key,
        })
    return out


def d(s):
    try:
        return datetime.strptime(s.strip()[:10], "%Y-%m-%d")
    except ValueError:
        return None


def main():
    today = datetime.now(KST).replace(tzinfo=None, hour=0, minute=0, second=0, microsecond=0)
    seen, keep = set(), []
    for key in KEYS:
        for p in range(1, 11):
            page = get(LIST.format(key=key, p=p))
            rows = parse(page, key)
            if not rows:
                break
            stop = True
            for it in rows:
                end = d(it["end"]) or d(it["regEnd"])
                if end and end >= today:
                    stop = False
                if it["id"] in seen:
                    continue
                seen.add(it["id"])
                if not end or end < today:
                    continue
                if "단체" in it["title"] or not any(k in it["target"] + it["title"] for k in KID):
                    continue
                keep.append(it)
            if stop:  # 최신순 목록이라 한 쪽 전체가 지난 일정이면 그만 읽음
                break
            time.sleep(1.5)
    try:
        prev = {x["id"]: x.get("firstSeen", "2026-12-01") for x in json.load(open("data/ticket.json", encoding="utf-8")).get("items", [])}
    except Exception:
        prev = None
    stamp = datetime.now(KST).strftime("%Y-%m-%d")
    for it in keep:
        it["firstSeen"] = (prev.get(it["id"], stamp) if prev is not None else "2026-12-01")
    for it in keep:
        try:
            dh = get(it["link"])
            dd = detail(dh)
            print("detail", it["id"], len(dh), list(dd))
            it.update(dd)
        except Exception as e:
            print("detail fail", it["id"], e)
        time.sleep(1)
    keep.sort(key=lambda x: x["regStart"])
    out = {"updated": datetime.now(KST).strftime("%Y-%m-%d %H:%M"), "source": "청주시 통합예약시스템",
           "sourceUrl": BASE + "index.do", "count": len(keep), "items": keep}
    with open("data/ticket.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"kept={len(keep)}")


if __name__ == "__main__":
    main()
