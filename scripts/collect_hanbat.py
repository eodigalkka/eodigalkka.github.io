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
    ev = {}
    for cell in re.findall(r"<td[^>]*>(.*?)</td>", html, re.S):
        dm = re.search(r"<em>(\d{1,2})</em>", cell)
        if not dm:
            continue
        for m in re.finditer(r"fn_detailInfo\(\s*(\d+)\s*\)[^>]*>(.*?)</a>", cell, re.S):
            cat = re.search(r"<i>(.*?)</i>", m.group(2))
            e = ev.setdefault(m.group(1), {"seq": m.group(1), "title": txt(re.sub(r"<span.*?</span>", "", m.group(2), flags=re.S)), "cat": cat.group(1) if cat else "", "days": []})
            e["days"].append(int(dm.group(1)))
    debug = {"listLen": len(html), "events": list(ev.values())}
    mv = html.find("function fn_moveCalendar")
    debug["moveFn"] = re.sub(r"\s+", " ", html[mv:mv + 800])
    dt = html.find("function fn_detailInfo")
    debug["detailFn"] = re.sub(r"\s+", " ", html[dt:dt + 500])
    det = {}
    for k in list(ev)[:4]:
        d = curl(BASE + f"cultureEventDetailInfo.do?seq={k}&menuSeq=6234")
        c = d.find('id="contents"')
        det[k] = txt(d[c:c + 20000])[:2500]
        time.sleep(0.3)
    debug["details"] = det
    u = curl("https://www.u-library.kr/")
    debug["ulib"] = sorted(set((txt(m.group(2))[:30], m.group(1)) for m in re.finditer(r'href="([^"]+)"[^>]*>(.*?)</a>', u, re.S) if re.search(r"강좌|행사|프로그램|문화|신청|교육|event|lecture|program", m.group(0), re.I)))[:80]
    debug["ulibLen"] = len(u)
    json.dump({"updated": now.strftime("%Y-%m-%d %H:%M"), "count": 0, "items": [], "debug": debug},
              open("data/hanbat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(html), len(ev))


if __name__ == "__main__":
    main()
