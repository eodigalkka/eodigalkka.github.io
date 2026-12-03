"""임시: 청주시립도서관 공지·행사 게시판에서 산타/북스마스 글 링크 찾기."""
import json, re, subprocess
U = "https://library.cheongju.go.kr/lib/front/index.php"
out = {}
for mp in ["community01", "community02", "community04", "community05", "culture01", "culture02"]:
    for kw in ["산타", "북스마스"]:
        url = f"{U}?g_page=community&m_page={mp}&search_field=title&search_value={kw}"
        h = subprocess.run(["curl", "-sL", "-m", "30", "-A", "Mozilla/5.0", url], capture_output=True).stdout.decode("utf-8", "replace")
        links = sorted(set(re.findall(r'href="([^"]*(?:bbs_idx|idx|seq|no)=[^"]*)"[^>]*>([^<]{0,80})', h)))[:15]
        out[mp + "|" + kw] = {"len": len(h), "title": (re.search(r"<title>(.*?)</title>", h, re.S) or [0, ""])[1][:60], "hits": [l for l in links if kw in l[1]] or links[:5],
                              "menu": sorted(set(re.findall(r"m_page=([a-z]+\d+)", h)))[:40]}
json.dump(out, open("data/libnotice_probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
