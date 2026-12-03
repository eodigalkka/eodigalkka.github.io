"""문화체육관광부 문화포털 '문화예술공연' 목록에서 충북·대전·세종 공연을 모아 data/culture.json 으로 저장합니다.
아이와 볼 만한 공연(제목·소개에 아이 관련 단어가 있는 것)에 kid 표시를 합니다. 키가 필요 없습니다."""
import html, json, re, sys, time, urllib.parse
from datetime import datetime, timedelta
from collect_library import UA, ages, KST
import subprocess

BASE = "https://www.mcst.go.kr/site/s_culture/culture/"
AREAS = {"충북": "cb", "대전": "djsj", "세종": "djsj"}
KID = ("어린이", "아동", "유아", "가족", "키즈", "인형극", "동화", "아이", "엄마", "아빠", "초등", "청소년", "패밀리", "그림책", "마술", "버블", "뮤지컬 「", "산타", "개월")


T0 = time.time()
LIMIT = 420


def get(url):
    for n in range(3):
        if time.time() - T0 > LIMIT:  # 문화포털이 느릴 때 5분 넘게 붙잡지 않기 (지난 데이터 유지)
            raise RuntimeError("문화포털 응답이 느려 이번 수집은 건너뜀")
        r = subprocess.run(["curl", "-sS", "-L", "--connect-timeout", "15", "--max-time", "30", "-A", UA, url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout.decode("utf-8", "replace")
        time.sleep(3 * (n + 1))
    raise RuntimeError("curl 실패: " + url)


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def dd(page, label):
    m = re.search(r"<dt>\s*" + label + r"\s*</dt>\s*<dd>(.*?)</dd>", page, re.S)
    return m.group(1) if m else ""


def d(s):
    m = re.match(r"(\d{4})\.(\d{2})\.(\d{2})", s.strip())
    return datetime(int(m[1]), int(m[2]), int(m[3])) if m else None


def main():
    now = datetime.now(KST).replace(tzinfo=None)
    try:
        old = json.load(open("data/culture.json", encoding="utf-8"))
        if now - datetime.strptime(old.get("updated", ""), "%Y-%m-%d %H:%M") < timedelta(hours=6):
            print("최근에 수집함: 건너뜀")
            return
        prev = {x["id"]: x.get("firstSeen", "2026-12-02") for x in old.get("items", [])}
        oldi = {x["id"]: x for x in old.get("items", [])}
    except Exception:
        prev, oldi = None, {}
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    stamp = now.strftime("%Y-%m-%d")
    out, total = [], 0
    for area, region in AREAS.items():
        for p in range(1, 11):
            page = get(BASE + "cultureList.jsp?" + urllib.parse.urlencode({"pCurrentPage": p, "pArea": area}))
            rows = re.findall(r'<a href="cultureView\.jsp\?pSeq=(\d+)[^"]*"\s+title="([^"]*)".*?<strong>기간</strong>:\s*([^<]*)</li>\s*<li><strong>장소</strong>:\s*([^<]*)</li>', page, re.S)
            if not rows:
                break
            for seq, title, per, place in rows:
                total += 1
                title = html.unescape(title)
                per = per.split("~")
                end = d(per[-1]) if per else None
                if end and end < today:
                    continue
                if "mc" + seq in oldi:  # 이미 상세를 읽은 공연은 다시 읽지 않음 (문화포털이 느려서)
                    x = dict(oldi["mc" + seq]); x["title"] = re.sub(r"^\[[^\]]+\]\s*", "", text(title)).strip()
                    out.append(x); continue
                time.sleep(1.5)
                try:
                    v = get(BASE + "cultureView.jsp?pSeq=" + seq)
                except Exception as e:  # 상세 하나가 실패해도 목록 정보로 계속
                    print("detail fail", seq, e, file=sys.stderr)
                    v = ""
                intro = text(v.split('class="view_con"', 1)[-1].split('class="culture-guide"', 1)[0])[:600]
                genre = text(dd(v, "분야"))
                kid = any(k in title + " " + intro for k in KID)
                link = re.search(r'<dt>\s*관련 누리집\s*</dt>\s*<dd>.*?href="([^"]+)"', v, re.S)
                plc = text(html.unescape(place)).replace("\xa0", " ")
                plc = plc.split("|", 1)[-1].strip()
                age_m = re.search(r"(?:관람\s*연령|관람연령|관람등급)\s*[:：]?\s*([^\s,.]{1,20}(?:\s*이상)?)", intro)
                age = age_m.group(1) if age_m else ""
                out.append({
                    "id": "mc" + seq,
                    "title": re.sub(r"^\[[^\]]+\]\s*", "", text(title)).strip(),
                    "genre": genre,
                    "region": "cj" if "청주" in title + plc else region,
                    "area": area,
                    "place": plc,
                    "start": per[0].strip() if per else "",
                    "end": per[-1].strip() if per else "",
                    "times": text(dd(v, "시간")),
                    "price": text(dd(v, "요금")),
                    "age": age,
                    "ages": ages(age) if age else None,
                    "kid": kid,
                    "link": html.unescape(link.group(1)) if link else "",
                    "view": BASE + "cultureView.jsp?pSeq=" + seq,
                    "firstSeen": (prev.get("mc" + seq, stamp) if prev is not None else "2026-12-02"),
                })
            time.sleep(1.0)
    out.sort(key=lambda x: x["start"])
    with open("data/culture.json", "w", encoding="utf-8") as f:
        json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "source": "문화체육관광부 문화포털 문화예술공연", "count": len(out),
                   "kidCount": sum(1 for x in out if x["kid"]), "items": out}, f, ensure_ascii=False, indent=1)
    print("culture listed", total, "kept", len(out), "kid", sum(1 for x in out if x["kid"]))


if __name__ == "__main__":
    main()
