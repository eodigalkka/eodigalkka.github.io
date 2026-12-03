"""청주시 시립도서관 '공지사항'에서 신청 없이 참여하는 아이·가족 행사(공연·축제·전시 등)를 모아 data/libnotice.json 에 저장합니다.
프로그램 신청 게시판에 없는 현장 참여 행사를 채우는 용도입니다. 새 글만 상세를 읽습니다."""
import json, re, subprocess, time, html as H
from datetime import datetime, date
from collect_library import KST, UA

U = "https://library.cheongju.go.kr/lib/front/index.php"
LIST = U + "?g_page=community&m_page=community01&page={p}"
KEEP = re.compile(r"크리스마스|성탄|공연|축제|인형극|마술|매직|전시|영화|음악회|산타|행사|이벤트|체험|어린이날|방학")
DROP = re.compile(r"채용|강사|수강생|모집|성인|어르신|휴관|공사|결과|당첨|변경|기간 연장|연장 운영|안내문|시스템|홈페이지|회원|좌석|희망도서|자원봉사|정규프로그램|독서교실|특강|교실")
KID = re.compile(r"어린이|아동|유아|영유아|가족|초등|아이|키즈|부모|자녀|어린이실|그림책|인형극|매직|마술|산타")


def get(url):
    r = subprocess.run(["curl", "-sL", "-m", "40", "-A", UA, url], capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def flat(h):
    h = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    h = re.sub(r"<br\s*/?>|</p>|</li>|</div>|</td>|</tr>|</h\d>", "\n", h)
    t = H.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")
    return "\n".join(l for l in (re.sub(r"[ \t]+", " ", x).strip() for x in t.split("\n")) if l)


def dates_in(s, year):
    out = []
    for m in re.finditer(r"(?:(20\d\d)\s*[.\-년]\s*)?(1[0-2]|0?[1-9])\s*[.\-월/]\s*(3[01]|[12]\d|0?[1-9])\s*일?", s):
        y = int(m.group(1) or year)
        try:
            out.append(date(y, int(m.group(2)), int(m.group(3))))
        except ValueError:
            pass
    return out


def detail(url, title, posted):
    t = flat(get(url))
    pm = re.search(r"(?:작성일|등록일|게시일|작성일자|등록일자)\s*[:：]?\s*(20\d\d)[.\-/]\s*(\d{1,2})[.\-/]\s*(\d{1,2})", t)
    if pm:
        posted = date(int(pm.group(1)), int(pm.group(2)), int(pm.group(3)))
    a = t.find(title[:12]) if title[:12] in t else 0
    body = t[a:a + 4000]
    for stop in ("이전글", "다음글", "목록"):
        k = body.find("\n" + stop)
        if k > 200:
            body = body[:k]
    info = {}
    for key, pat in (("when", r"(?:일\s*시|일\s*자|기\s*간|날\s*짜|운영\s*일|공연\s*일)"), ("place", r"(?:장\s*소|위\s*치)"),
                     ("target", r"(?:대\s*상|참여\s*대상)"), ("how", r"(?:참여\s*방법|신청\s*방법|접\s*수|참\s*여)"), ("fee", r"(?:참가비|관람료|비\s*용)")):
        m = re.search(r"(?:^|\n)\s*[-○●■□▶◆·※*]?\s*(?:운영|행사|공연|전시|교육|체험)?\s*" + pat + r"\s*[:：]\s*([^\n]{2,100})", body)
        if m:
            info[key] = m.group(1).strip()
    year = posted.year
    ds = dates_in(info.get("when", ""), year) or dates_in(title, year)
    if not ds:  # '일시:' 줄이 없을 때: 본문에서 게시일 이후 날짜만 (게시일 자체·과거 날짜 제외)
        bt = re.sub(r"(?:신청|모집|접수|마감)[^\n]{0,25}", " ", body[len(title):2500])
        cand = [d for d in dates_in(bt, year) if d > posted]
        # 본문 보조 인식에서는 연도를 넘기는 추정(1월 등)을 하지 않음: 누리집 공통 문구가 섞이기 쉬움
        ds = sorted(set(cand))[:6]
        if ds:
            info.setdefault("when", "본문 날짜 기준: " + ", ".join(f"{d.month}/{d.day}" for d in ds[:4]) + " (공지 확인)")
    if ds and posted.month == 12 and ds[0].month < 6:
        ds = [date(d.year + 1, d.month, d.day) if d.year == year else d for d in ds]
    tm = re.search(r"(\d{1,2}:\d{2})\s*(?:~|-)\s*(\d{1,2}:\d{2})", info.get("when", "") + " " + title) or re.search(r"(\d{1,2})시", info.get("when", "") + " " + title)
    return {"info": info, "start": ds[0].isoformat() if ds else "", "end": (max(ds) if ds else None).isoformat() if ds else "",
            "time": (tm.group(1) + (" ~ " + tm.group(2) if tm.lastindex and tm.lastindex > 1 else "") if tm and ":" in tm.group(0) else (tm.group(1) + "시" if tm else "")),
            "kid": bool(KID.search(title + " " + body[:1500])), "bodyLen": len(body), "posted": posted.isoformat(), "v": 4,
            "fb": [d.isoformat() for d in ds] if info.get("when", "").startswith("본문 날짜") else []}


def main():
    now = datetime.now(KST).replace(tzinfo=None)
    today = now.date()
    try:
        old = {x["id"]: x for x in json.load(open("data/libnotice.json", encoding="utf-8")).get("items", [])}
    except Exception:
        old = {}
    rows, dbg = [], []
    for p in range(1, 9):
        h = get(LIST.format(p=p))
        if "WG_StartWebGate" in h:
            print("도서관 누리집 접속 대기열 작동 중: 지난 데이터 유지"); return
        n = 0
        for m in re.finditer(r'<a[^>]+href="(\./index\.php\?g_page=community&(?:amp;)?m_page=community01[^"]*?bb_code=([^"&]+)[^"]*)"[^>]*>(.*?)</a>', h, re.S):
            title = re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", m.group(3)))).replace("NEW", "").strip()
            if not title:
                continue
            seg = h[m.end():m.end() + 600]
            dm = re.search(r"(20\d\d|\d\d)[.\-/](\d\d)[.\-/](\d\d)", seg)
            posted = date(int(dm.group(1)) % 100 + 2000, int(dm.group(2)), int(dm.group(3))) if dm else today
            if not rows and not dm:
                dbg.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "|", seg))[:400])
            tag = re.search(r"^\[([^\]]+)\]", title)
            rows.append({"bb": m.group(2), "title": title, "posted": posted, "lib": tag.group(1) if tag else "",
                         "link": U + "?g_page=community&m_page=community01&bb_code=" + m.group(2) + "&view=read"})
            n += 1
        if not n:
            break
        if (today - max(r["posted"] for r in rows[-n:])).days > 45:  # 위에 고정된 오래된 공지는 무시하고, 이 쪽의 가장 최근 글 기준
            break
        time.sleep(0.5)
    try:
        fix = {k: v for k, v in json.load(open("data/notice_fix.json", encoding="utf-8")).items() if not k.startswith("_")}
    except Exception:
        fix = {}
    items, seen, checked, skipped = [], set(), 0, []
    for r in rows:
        if r["bb"] in seen or not KEEP.search(r["title"]) or DROP.search(r["title"]):
            if re.search("가로수|테마축제", r["title"]):
                skipped.append([r["title"][:40], "filtered"])
            continue
        seen.add(r["bb"])
        rid = "ln" + r["bb"]
        d = old.get(rid, {}).get("_d")
        if d is None or d.get("v") != 4 or d.get("bodyLen", 0) < 150:  # 빈 화면(대기열·오류)으로 읽힌 글은 다시 읽기
            prev = d
            try:
                d = detail(r["link"], r["title"], r["posted"])
            except Exception as e:
                print("detail fail", rid, e); d = {"bodyLen": 0}
            if d.get("bodyLen", 0) < 150 and prev and prev.get("bodyLen", 0) >= 150:
                d = prev  # 이번에 빈 화면이면 지난번에 읽은 내용 유지
            fk = next((k for k in fix if k in r["title"]), None)
            if d.get("bodyLen", 0) < 150 and fk:  # 포스터로 확인해 둔 행사는 빈 화면이어도 유지
                v = fix[fk]
                d = {"info": v.get("info", {}), "start": v["start"], "end": v["end"], "time": v.get("time", ""), "kid": True,
                     "bodyLen": 0, "fromFix": True, "posted": r["posted"].isoformat(), "v": 4, "fb": []}
            checked += 1
            time.sleep(0.5)
        if d.get("bodyLen", 0) < 150 and not d.get("fromFix"):
            skipped.append([r["title"][:40], "empty-page", d.get("bodyLen")]); continue
        if not d.get("kid") or not d.get("start"):
            skipped.append([r["title"][:40], d.get("kid"), d.get("start"), d.get("info")])
            continue
        if d["end"] < today.isoformat():
            continue
        lib = r["lib"] if "도서관" in r["lib"] or len(r["lib"]) <= 6 and "월" not in r["lib"] else ""
        if not lib:
            pm = re.search(r"([가-힣]+도서관)", d["info"].get("place", "") + " " + r["title"])
            lib = pm.group(1) if pm else ""
        items.append({"id": rid, "title": re.sub(r"^\[[^\]]+\]\s*", "", r["title"]), "lib": lib, "posted": d.get("posted") or r["posted"].isoformat(),
                      "start": d["start"], "end": d["end"], "time": d["time"], "info": d["info"], "link": r["link"],
                      "firstSeen": old.get(rid, {}).get("firstSeen") or today.isoformat(), "_d": d})
    # 본문 날짜 보조 인식: 여러 공지에 똑같이 나오는 날짜는 누리집 공통 문구(휴관일 등)로 보고 뺍니다
    from collections import Counter
    cnt = Counter(x for it in items for x in set(it["_d"].get("fb", [])))
    noise = {x for x, c in cnt.items() if c >= 3}
    keep = []
    for it in items:
        fb = it["_d"].get("fb", [])
        if fb:
            ds = [x for x in fb if x not in noise]
            if not ds:
                skipped.append([it["title"][:40], "noise-dates", fb]); continue
            it["start"], it["end"] = ds[0], max(ds)
            it["info"] = dict(it["info"], when="본문 날짜 기준: " + ", ".join(f"{int(x[5:7])}/{int(x[8:])}" for x in ds[:4]) + " (공지 확인)")
            if it["end"] < today.isoformat():
                continue
        keep.append(it)
    items = keep
    # 공지 포스터로 직접 확인한 값 덮어쓰기 (data/notice_fix.json)
    for it in items:
        for k, v in fix.items():
            if k in it["title"]:
                for f in ("start", "end", "time"):
                    if f in v:
                        it[f] = v[f]
                it["info"] = dict(v.get("info", it["info"]))
                it["checked"] = v.get("checked", "")
    items = [it for it in items if it["end"] >= today.isoformat()]
    # 같은 제목의 공지가 두 번 올라온 경우 최근 글 하나만
    best = {}
    for it in items:
        k = re.sub(r"[^가-힣a-zA-Z0-9]", "", it["title"])
        if k not in best or it["posted"] > best[k]["posted"]:
            best[k] = it
    items = list(best.values())
    items.sort(key=lambda x: (x["start"], x["title"]))
    json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "source": "청주시 시립도서관 공지사항", "scanned": len(rows), "checked": checked,
               "count": len(items), "noise": sorted(noise), "dbg": dbg, "skipped": skipped, "items": items}, open("data/libnotice.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("scanned", len(rows), "kept", len(items))


if __name__ == "__main__":
    main()
