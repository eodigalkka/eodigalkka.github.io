"""질병관리청 어린이 국가예방접종 위탁의료기관(청주) 수집. 인증키: DATA_GO_KR_KEY4.
1단계: 요청 주소·파라미터 확인용으로 응답 앞부분을 data/vaccine_probe.json 에 남깁니다."""
import json, os, urllib.parse, urllib.request
KEY = os.environ.get("DATA_GO_KR_KEY4", "").strip()
BASES = ["https://apis.data.go.kr/1790387/orglist3", "http://apis.data.go.kr/1790387/orglist3",
         "https://apis.data.go.kr/1790387/OrgList3", "https://apis.data.go.kr/1790387/vcnOrgList3"]


def call(base, op, **p):
    q = urllib.parse.urlencode({"serviceKey": KEY, **p})
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{base}/{op}?{q}", headers={"User-Agent": "eodigalkka.github.io"}), timeout=40) as r:
            return r.status, r.read()[:3000].decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:800].decode("utf-8", "replace")
    except Exception as e:
        return -1, str(e)[:300]


def main():
    if not KEY:
        print("DATA_GO_KR_KEY4 없음"); return
    out = {}
    for b in BASES:
        st, body = call(b, "getCondBrtcCd3")
        out[b + "/getCondBrtcCd3"] = [st, body]
        if st == 200 and "<" in body and "SERVICE" not in body[:400].upper():
            out[b + "/getCondSggCd3"] = call(b, "getCondSggCd3", brtcCd="4300000")
            out[b + "/getOrgList3"] = call(b, "getOrgList3", pageNo=1, numOfRows=5)
            break
    json.dump(out, open("data/vaccine_probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: v[0] for k, v in out.items()})


if __name__ == "__main__":
    main()
