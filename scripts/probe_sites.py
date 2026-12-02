"""대전·세종 도서관/체험 예약 사이트 구조 조사용(임시). 각 시작 페이지에서 프로그램 관련 링크를 모아 probe/links.json 에 저장."""
import json, re, subprocess, sys
from urllib.parse import urljoin
START = sys.argv[1:] or []
KW = re.compile(r"강좌|행사|프로그램|문화|신청|예약|체험|교육|event|lecture|program|reserv|edu", re.I)
out = {}
for u in START:
    try:
        html = subprocess.run(["curl", "-sL", "-m", "40", "-A", "Mozilla/5.0 eodigalkka.github.io", "-k", u],
                              capture_output=True).stdout.decode("utf-8", "replace")
    except Exception as e:
        out[u] = {"error": str(e)}; continue
    i = START.index(u)
    open(f"probe/raw_{i}.html", "w", encoding="utf-8").write(html[:400000])
    links = []
    for m in re.finditer(r'<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
        text = re.sub(r"<[^>]+>|\s+", " ", m.group(2)).strip()
        href = urljoin(u, m.group(1))
        if (KW.search(text) or KW.search(href)) and len(text) < 40 and not href.startswith("javascript"):
            links.append([text, href])
    seen, uniq = set(), []
    for l in links:
        if l[1] not in seen:
            seen.add(l[1]); uniq.append(l)
    out[u] = {"len": len(html), "title": (re.search(r"<title>(.*?)</title>", html, re.S | re.I) or [None, ""])[1].strip()[:80], "links": uniq[:150]}
json.dump(out, open("probe/links.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v.get("len") for k, v in out.items()})
