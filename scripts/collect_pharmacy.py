"""국립중앙의료원 전국 약국 정보(공공데이터포털)에서 청주시 약국의 요일별 운영 시간을 받아
밤늦게(21시 이후) 또는 일요일·공휴일에 여는 약국만 data/pharmacy.json 에 저장합니다.
인증키는 GitHub Secrets 의 DATA_GO_KR_KEY(일반 인증키 Decoding)에서 읽습니다."""
import json, os, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from collect_library import KST

KEY = os.environ.get("DATA_GO_KR_KEY", "").strip()
URL = "https://apis.data.go.kr/B552657/ErmctInsttInfoInqireService/getParmacyListInfoInqire"
DAYS = ["월", "화", "수", "목", "금", "토", "일", "공휴일"]


def call(**p):
    p["serviceKey"] = KEY
    req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(p), headers={"User-Agent": "eodigalkka.github.io"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read()
    try:
        return ET.fromstring(raw)
    except ET.ParseError:
        raise RuntimeError("XML 아님: " + raw[:200].decode("utf-8", "replace"))


def t(el, tag):
    x = el.find(tag)
    return (x.text or "").strip() if x is not None and x.text else ""


def hhmm(s):
    return s[:2] + ":" + s[2:] if len(s) == 4 else ""


def main():
    if not KEY:
        print("DATA_GO_KR_KEY 없음: 약국 수집을 건너뜁니다.")
        return
    now = datetime.now(KST).replace(tzinfo=None)
    try:
        old = json.load(open("data/pharmacy.json", encoding="utf-8"))
        if now - datetime.strptime(old.get("updated", ""), "%Y-%m-%d %H:%M") < timedelta(hours=20):
            print("오늘 이미 수집함: 건너뜀")
            return
    except Exception:
        pass
    rows, page = [], 1
    while page <= 10:
        root = call(Q0="충청북도", pageNo=page, numOfRows=500)
        code = t(root, ".//resultCode")
        if code and code not in ("00", "0"):
            raise RuntimeError("API 오류 " + code + " " + t(root, ".//resultMsg"))
        items = root.findall(".//item")
        rows += items
        total = int(t(root, ".//totalCount") or 0)
        print("page", page, "items", len(items), "total", total)
        if len(rows) >= total or not items:
            break
        page += 1
        time.sleep(0.5)
    out = []
    for it in rows:
        addr = t(it, "dutyAddr")
        if "청주" not in addr:
            continue
        hours = []
        for i in range(1, 9):
            s, c = t(it, f"dutyTime{i}s"), t(it, f"dutyTime{i}c")
            hours.append([hhmm(s), hhmm(c)] if s and c else None)
        late = any(h and (h[1] >= "21:00" or h[1] < h[0]) for h in hours[:5])
        sun, hol = hours[6] is not None, hours[7] is not None
        if not (late or sun or hol):
            continue
        gu = next((g for g in ("상당구", "서원구", "흥덕구", "청원구") if g in addr), "")
        out.append({"id": t(it, "hpid"), "name": t(it, "dutyName"), "addr": addr, "gu": gu,
                    "tel": t(it, "dutyTel1"), "hours": hours, "late": late, "sun": sun, "hol": hol})
    out.sort(key=lambda x: (x["gu"], x["name"]))
    with open("data/pharmacy.json", "w", encoding="utf-8") as f:
        json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "source": "국립중앙의료원 전국 약국 정보(공공데이터포털)",
                   "checked": sum(1 for r in rows if "청주" in t(r, "dutyAddr")), "count": len(out), "items": out}, f, ensure_ascii=False, indent=1)
    print("청주 약국", sum(1 for r in rows if "청주" in t(r, "dutyAddr")), "그중 야간·휴일", len(out))


if __name__ == "__main__":
    main()
