"""임시: 청주시립도서관 공지사항에서 산타/북스마스 글 링크 찾기."""
import json, re, subprocess
U = "https://library.cheongju.go.kr/lib/front/index.php"
out = {"hits": [], "sample": "", "form": ""}
for p in range(1, 8):
    h = subprocess.run(["curl", "-sL", "-m", "30", "-A", "Mozilla/5.0", f"{U}?g_page=community&m_page=community01&page={p}"], capture_output=True).stdout.decode("utf-8", "replace")
    if p == 1:
        i = h.find("<table"); out["sample"] = re.sub(r"\s+", " ", h[i:i + 3000])
        f = h.find("<form"); out["form"] = re.sub(r"\s+", " ", h[f:f + 1500])
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', h, re.S):
        t = re.sub(r"<[^>]+>|\s+", " ", m.group(2)).strip()
        if re.search(r"산타|북스마스|크리스마스|성탄", t):
            out["hits"].append([p, t[:80], m.group(1)])
json.dump(out, open("data/libnotice_probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
