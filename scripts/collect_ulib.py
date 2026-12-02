"""대전공공도서관 통합 누리집(u-library.kr) 문화행사에서 아이·가족 대상 행사를 모아 data/ulib.json 에 저장합니다.
목록(도서관명·행사명·행사일자·장소)을 읽고, 새 행사만 상세에서 대상·시간·참여 방법을 확인합니다."""
import html as H, json, re, subprocess, time
from datetime import datetime
from collect_library import KST

BASE = "https://www.u-library.kr"
KID = re.compile(r"어린이|가족|유아|아동|초등|키즈|인형극|마술|그림책|동화|부모와|자녀|크리스마스|아이와|아이랑|방학")
KID_T = re.compile(r"어린이|유아|아동|초등|가족|자녀|부모|[0-9]\s*세|미취학|영유아|학년")
ADULT = re.compile(r"성인|어르신|학부모|인문학|직장인|시니어|노인|중장년|은퇴")


def curl(url):
    return subprocess.run(["curl", "-sL", "-m", "40", "-A", "Mozilla/5.0 eodigalkka.github.io", url],
                          capture_output=True).stdout.decode("utf-8", "replace")


def txt(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<br\s*/?>|</p>|</li>", "\n", s)
    s = H.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ")
    return re.sub(r"[ \t]+", " ", s).strip()


def one(s):
    return re.sub(r"\s+", " ", s).strip()


def field(body, names):
    for n in names:
        m = re.search(r"(?:^|\n|○|■|-|\()\s*" + n + r"\s*\)?\s*[:：]?\s*([^\n○■]{2,90})", body)
        if m:
            return one(m.group(1)).strip(" :")
    return ""


def detail(eid):
    d = curl(f"{BASE}/event/detail/{eid}")
    k = d.find('class="boardContent"')
    body = txt(d[k:k + 30000]) if k >= 0 else ""
    body = body.split("목록")[0]
    return {
        "target": field(body, [r"대\s*상", r"참여\s*대상", r"신청\s*대상"]),
        "when": field(body, [r"일\s*시", r"일\s*정", r"공연\s*일시"]),
        "how": field(body, [r"참여\s*방법", r"신청\s*방법", r"접수\s*방법", r"참여\s*신청", r"신\s*청", r"접\s*수"]),
        "fee": field(body, [r"참가비", r"참여비", r"관람료", r"비\s*용"]),
    }


def main():
    now = datetime.now(KST).replace(tzinfo=None)
    today = now.strftime("%Y-%m-%d")
    try:
        old = {x["id"]: x for x in json.load(open("data/ulib.json", encoding="utf-8")).get("items", [])}
    except Exception:
        old = {}
    rows = []
    for pn in range(1, 8):
        h = curl(f"{BASE}/event/list?pn={pn}")
        got = 0
        for tr in re.findall(r"<tr>(.*?)</tr>", h, re.S):
            tds = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
            a = re.search(r"/event/detail/(\d+)", tr)
            if len(tds) < 5 or not a:
                continue
            got += 1
            dates = re.findall(r"\d{4}-\d{2}-\d{2}", tds[3])
            if not dates:
                continue
            rows.append({"eid": a.group(1), "lib": one(txt(tds[1])), "title": one(txt(tds[2])),
                         "start": dates[0], "end": dates[-1], "place": one(txt(tds[4]))})
        if not got or (rows and max(r["end"] for r in rows[-got:]) < today):
            break
        time.sleep(0.3)
    items = []
    for r in rows:
        if r["end"] < today or ADULT.search(r["title"]):
            continue
        rid = "ul" + r["eid"]
        info = old.get(rid, {}).get("info")
        if info is None:
            try:
                info = detail(r["eid"])
            except Exception as e:
                info = {"err": str(e)[:60]}
            time.sleep(0.3)
        if not (KID.search(r["title"]) or KID_T.search(info.get("target", ""))):
            continue
        tm = re.search(r"(\d{1,2}:\d{2})(?:\s*~\s*(\d{1,2}:\d{2}))?", info.get("when", ""))
        items.append({**r, "id": rid, "info": info,
                      "time": (tm.group(1) + (" ~ " + tm.group(2) if tm.group(2) else "")) if tm else "",
                      "link": f"{BASE}/event/detail/{r['eid']}",
                      "firstSeen": old.get(rid, {}).get("firstSeen") or today})
    items.sort(key=lambda x: (x["start"], x["title"]))
    json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "source": "대전공공도서관 통합 누리집 문화행사",
               "sourceUrl": BASE + "/event/list", "checked": len(rows), "count": len(items), "items": items},
              open("data/ulib.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rows", len(rows), "kids", len(items))


if __name__ == "__main__":
    main()
