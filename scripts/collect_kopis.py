"""공연예술통합전산망(KOPIS) 공식 API에서 청주·충북·대전·세종의 아동 공연을 모아 data/kopis.json 으로 저장합니다.
API 키는 GitHub 저장소 Secrets의 KOPIS_KEY 에서 읽습니다. 키가 없으면 아무것도 하지 않습니다."""
import json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from collect_library import ages, KST

KEY = os.environ.get("KOPIS_KEY", "").strip()
API = "http://www.kopis.or.kr/openApi/restful/"
AREAS = {"43": "cb", "30": "djsj", "36": "djsj"}  # 충북, 대전, 세종 (청주는 충북 안에서 구분)


def call(path, **params):
    params["service"] = KEY
    url = API + path + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "eodigalkka.github.io"}), timeout=30) as r:
        return ET.fromstring(r.read())


def t(el, tag):
    x = el.find(tag)
    return (x.text or "").strip() if x is not None and x.text else ""


def main():
    if not KEY:
        print("KOPIS_KEY 없음: 공연 수집을 건너뜁니다.")
        return
    now = datetime.now(KST).replace(tzinfo=None)
    try:  # 공연 정보는 자주 안 바뀌어서 6시간에 한 번만 새로 읽음
        last = json.load(open("data/kopis.json", encoding="utf-8")).get("updated", "")
        if last and now - datetime.strptime(last, "%Y-%m-%d %H:%M") < timedelta(hours=6):
            print("최근에 수집함: 건너뜀")
            return
    except Exception:
        pass
    st, ed = now.strftime("%Y%m%d"), (now + timedelta(days=75)).strftime("%Y%m%d")
    try:
        prev = {x["id"]: x.get("firstSeen", "2026-12-01") for x in json.load(open("data/kopis.json", encoding="utf-8")).get("items", [])}
    except Exception:
        prev = None
    stamp = now.strftime("%Y-%m-%d")
    out, seen = [], set()
    for code, region in AREAS.items():
        for page in range(1, 6):
            root = call("pblprfr", stdate=st, eddate=ed, cpage=page, rows=100, signgucode=code, kidstate="Y")
            rows = root.findall("db")
            for db in rows:
                pid = t(db, "mt20id")
                if not pid or pid in seen:
                    continue
                seen.add(pid)
                time.sleep(0.3)
                try:
                    d = call("pblprfr/" + pid).find("db")
                except Exception as e:
                    print("detail fail", pid, e, file=sys.stderr)
                    continue
                if d is None:
                    continue
                area = t(d, "area")
                place = t(d, "fcltynm")
                reg = "cj" if "청주" in area + place else region
                links = [(t(r, "relatenm"), t(r, "relateurl")) for r in d.findall("relates/relate") if t(r, "relateurl")]
                age = t(d, "prfage")
                out.append({
                    "id": "kp" + pid,
                    "title": t(d, "prfnm"),
                    "place": place,
                    "area": area,
                    "region": reg,
                    "start": t(d, "prfpdfrom"),
                    "end": t(d, "prfpdto"),
                    "times": t(d, "dtguidance"),
                    "age": age,
                    "ages": ages(age) or (["0", "4", "8"] if "전체" in age else None),
                    "price": t(d, "pcseguidance"),
                    "state": t(d, "prfstate"),
                    "genre": t(d, "genrenm"),
                    "links": links[:3],
                    "kopis": "https://www.kopis.or.kr/por/db/pblprfr/pblprfrView.do?menuId=MNU_00020&mt20Id=" + pid,
                    "firstSeen": (prev.get("kp" + pid, stamp) if prev is not None else "2026-12-01"),
                })
            if len(rows) < 100:
                break
    out.sort(key=lambda x: x["start"])
    with open("data/kopis.json", "w", encoding="utf-8") as f:
        json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "source": "공연예술통합전산망(KOPIS)", "count": len(out), "items": out}, f, ensure_ascii=False, indent=1)
    print("kopis kept", len(out))


if __name__ == "__main__":
    main()
