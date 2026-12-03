"""질병관리청 어린이 국가예방접종 위탁의료기관 중 청주 기관을 data/vaccine.json 에 저장합니다. 인증키: DATA_GO_KR_KEY4. 하루 1번."""
import json, os, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from collect_library import KST

KEY = os.environ.get("DATA_GO_KR_KEY4", "").strip()
B = "https://apis.data.go.kr/1790387/orglist3"
SGG = {"43111": "상당구", "43112": "서원구", "43113": "흥덕구", "43114": "청원구"}


def call(op, **p):
    q = urllib.parse.urlencode({"serviceKey": KEY, **p})
    with urllib.request.urlopen(urllib.request.Request(f"{B}/{op}?{q}", headers={"User-Agent": "eodigalkka.github.io"}), timeout=60) as r:
        root = ET.fromstring(r.read())
    code = (root.findtext(".//resultCode") or "").strip()
    if code != "00":
        raise RuntimeError(code + " " + (root.findtext(".//resultMsg") or ""))
    return root


def main():
    if not KEY:
        print("DATA_GO_KR_KEY4 없음"); return
    now = datetime.now(KST).replace(tzinfo=None)
    try:
        old = json.load(open("data/vaccine.json", encoding="utf-8"))
        if old.get("count") and now - datetime.strptime(old["updated"], "%Y-%m-%d %H:%M") < timedelta(hours=20):
            print("오늘 이미 수집함"); return
    except Exception:
        pass
    items, log = [], {}
    for sgg, gu in SGG.items():
        page, n = 1, 0
        while page <= 20:
            root = call("getOrgList3", brtcCd="4300000000", sggCd=sgg, pageNo=page, numOfRows=100)
            rows = root.findall(".//item")
            for it in rows:
                v = [x.findtext("vcnNm") or "" for x in it.findall(".//vcnInfo")]
                codes = [x.findtext("vcncd") or "" for x in it.findall(".//vcnInfo")]
                addr = (it.findtext("orgAddr") or "").strip()
                if "청주" not in addr:
                    continue
                items.append({"id": it.findtext("orgcd"), "name": (it.findtext("orgnm") or "").strip(), "tel": (it.findtext("orgTlno") or "").strip(),
                              "addr": addr, "gu": gu, "flu": "0901" in codes, "vcn": v})
                n += 1
            if page >= int(root.findtext(".//maxPage") or 1) or not rows:
                break
            page += 1
            time.sleep(0.4)
        log[gu] = n
    seen, uniq = set(), []
    for x in items:
        if x["id"] not in seen:
            seen.add(x["id"]); uniq.append(x)
    uniq.sort(key=lambda x: (x["gu"], x["name"]))
    if not uniq:
        raise SystemExit("청주 기관을 하나도 못 받음: " + json.dumps(log, ensure_ascii=False))
    json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "source": "질병관리청 어린이 국가예방접종 위탁의료기관 조회 (공공데이터포털)",
               "count": len(uniq), "log": log, "items": uniq}, open("data/vaccine.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(log, len(uniq))


if __name__ == "__main__":
    main()
