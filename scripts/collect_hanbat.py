"""대전 한밭도서관 행사안내(cultureEventList)에서 아이 대상 행사를 모아 data/hanbat.json 에 저장합니다."""
import json, re, subprocess, time
from datetime import datetime
from collect_library import KST

BASE = "https://www.daejeon.go.kr/hanbatlibrary/"
LIST = BASE + "cultureEventListView.do?menuSeq=6234"


def curl(url):
    return subprocess.run(["curl", "-sL", "-m", "40", "-A", "Mozilla/5.0 eodigalkka.github.io", url],
                          capture_output=True).stdout.decode("utf-8", "replace")


def txt(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S))).strip()


def main():
    now = datetime.now(KST).replace(tzinfo=None)
    html = curl(LIST)
    seqs = []
    for m in re.finditer(r'seq=(\d+)[^>]*>(.*?)</a>', html, re.S):
        if m.group(1) not in [s for s, _ in seqs]:
            seqs.append((m.group(1), txt(m.group(2))))
    i = html.find("<table")
    debug = {"listLen": len(html), "seqs": seqs[:40], "listTable": re.sub(r"\s+", " ", html[i:i + 9000]) if i >= 0 else txt(html)[:4000]}
    k = html.find("미리메리")
    debug["around"] = re.sub(r"\s+", " ", html[max(0, k - 3000):k + 2000]) if k >= 0 else "none"
    debug["calls"] = sorted(set(re.findall(r"(?:onclick|href)=\"([^\"]{0,120})\"", html)))[:80]
    if seqs:
        d = curl(BASE + f"cultureEventDetailInfo.do?seq={seqs[0][0]}&menuSeq=6234")
        j = d.find("<table")
        debug["detail"] = re.sub(r"\s+", " ", d[j:j + 6000]) if j >= 0 else txt(d)[:4000]
    json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "count": 0, "items": [], "debug": debug},
              open("data/hanbat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(html), len(seqs))


if __name__ == "__main__":
    main()
