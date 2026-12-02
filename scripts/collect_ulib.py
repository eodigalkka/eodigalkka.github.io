"""대전공공도서관 통합 누리집(u-library.kr) 문화행사에서 아이 대상 행사를 모아 data/ulib.json 에 저장합니다."""
import json, re, subprocess, time
from datetime import datetime
from collect_library import KST

BASE = "https://www.u-library.kr"


def curl(url):
    return subprocess.run(["curl", "-sL", "-m", "40", "-A", "Mozilla/5.0 eodigalkka.github.io", url],
                          capture_output=True).stdout.decode("utf-8", "replace")


def txt(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S))).replace("&nbsp;", " ").strip()


def main():
    now = datetime.now(KST).replace(tzinfo=None)
    debug = {}
    h = curl(BASE + "/event/list")
    i = h.find("/event/detail/")
    debug["listLen"] = len(h)
    debug["listChunk"] = re.sub(r"\s+", " ", h[max(0, i - 2500):i + 5000])
    pg = re.findall(r'href="([^"]*(?:page|pageIndex|currentPage)[^"]*)"', h)
    debug["paging"] = sorted(set(pg))[:20]
    ids = re.findall(r"/event/detail/(\d+)", h)
    debug["ids"] = ids[:40]
    if ids:
        d = curl(BASE + "/event/detail/" + ids[0])
        k = d.find("<h3")
        debug["detail"] = re.sub(r"\s+", " ", d[max(0, k):k + 7000])
    json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "count": 0, "items": [], "debug": debug},
              open("data/ulib.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(h), len(ids))


if __name__ == "__main__":
    main()
