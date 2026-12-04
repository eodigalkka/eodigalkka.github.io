"""청주댕냥: '오늘 새로 공고된 청주 보호소 아이들' 카드 이미지 만들기
- 입력: data/pet_rescue.json (collect_pet.py 가 모은 구조동물)
- 출력: dn/card/card1.jpg 한 장 (가로 900px, 세로는 마릿수에 맞춤), , dn/card/card.json (제목·본문 초안)
- 고르는 순서: ① 청주에서 가장 최근 공고일(7일 안)의 아이들 → ② 없으면 오늘 충북 전체
- 카드에는 카페 이름·사이트 주소·전화번호를 넣지 않습니다(동네생활 규칙과 당근 제재 트리거 회피).
- 같은 아이들로 이미 만들었으면 다시 만들지 않습니다(커밋이 30분마다 쌓이지 않게).
"""
import io, json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

KST = timezone(timedelta(hours=9))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dn", "card")
BOLD = os.path.join(ROOT, "fonts", "kr-bold.woff")
MED = os.path.join(ROOT, "fonts", "kr-medium.woff")
W = 900
MAXN = 12        # 하루 최대 12마리
PER = 6          # 카드 한 장(900x1200, 3:4)에 최대 6마리 — 더 많으면 두 장
BG, INK, SUB, ACC = (255, 244, 226), (43, 27, 18), (120, 96, 80), (232, 104, 42)


def font(path, size):
    return ImageFont.truetype(path, size)


def ymd(s):
    try:
        return datetime.strptime(s, "%Y%m%d").date()
    except Exception:
        return None


def pick(items, today):
    """청주에서 가장 최근에 새로 공고된 날(최근 7일 안)의 아이들. 없으면 오늘 충북 전체."""
    live = [i for i in items if i.get("state", "보호중").startswith(("보호", "공고"))]
    cj = [i for i in live if i.get("cj") and ymd(i.get("ns")) and today - timedelta(days=6) <= ymd(i["ns"]) <= today]
    if cj:
        last = max(ymd(i["ns"]) for i in cj)
        grp = [i for i in cj if ymd(i["ns"]) == last]
        if last == today:
            return grp, "오늘 새로 공고된 청주 보호소 아이들", "today", last
        return grp, f"{last.month}월 {last.day}일 새로 공고된 청주 보호소 아이들", "recent", last
    b = [i for i in live if ymd(i.get("ns")) == today]
    if b:
        return b, "오늘 새로 공고된 충북 보호소 아이들", "chungbuk", today
    return [], "", "none", today


def clean_age(s):
    s = s or ""
    y = "".join(c for c in s[:4] if c.isdigit())
    if len(y) == 4:
        return f"{y}년생(60일 미만)" if "60일" in s else f"{y}년생"
    return s.replace("(년생)", "년생")


def label(i):
    sex = {"M": "수컷", "F": "암컷"}.get(i.get("sex"), "성별 미상")
    neu = {"Y": "중성화 O", "N": "중성화 X"}.get(i.get("neu"), "중성화 미상")
    kg = (i.get("kg") or "").replace("(Kg)", "kg").replace("(kg)", "kg")
    up = "개" if i.get("up") == "개" else i.get("up") or ""
    return {
        "l1": f"{up} · {i.get('kind','')}",
        "l2": f"{sex} · {neu}",
        "l3": " · ".join(x for x in (clean_age(i.get("age")), kg) if x),
        "l4": f"발견 {short(i.get('org',''))} {i.get('place','')}".strip(),
        "l5": f"공고 ~{md(i.get('ne'))} · {i.get('care','')}",
        "l6": i.get("notice", ""),
    }


def short(org):
    return org.replace("충청북도 ", "")


def md(s):
    d = ymd(s or "")
    return f"{d.month}/{d.day}" if d else "-"


def photo(url):
    if url:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "eodigalkka.github.io"})
            with urllib.request.urlopen(req, timeout=20) as r:
                im = Image.open(io.BytesIO(r.read())).convert("RGB")
            return ImageOps.exif_transpose(im)
        except Exception as e:
            print("사진 실패", url, str(e)[:80])
    return None


def whole(im, w, h):
    """사진을 자르지 않고 칸 안에 통째로 넣는다. 남는 곳은 같은 사진을 흐리게 채운다."""
    if im is None:
        ph = Image.new("RGB", (w, h), (225, 214, 200))
        d = ImageDraw.Draw(ph)
        f = font(MED, 28)
        t = "사진 준비 중"
        d.text(((w - d.textlength(t, font=f)) / 2, h / 2 - 18), t, font=f, fill=SUB)
        return ph
    back = ImageOps.fit(im, (w, h)).filter(ImageFilter.GaussianBlur(18))
    back = Image.blend(back, Image.new("RGB", (w, h), (255, 255, 255)), 0.35)
    fg = ImageOps.contain(im, (w, h))
    back.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2))
    return back


def fit(d, text, f, maxw):
    if d.textlength(text, font=f) <= maxw:
        return text
    while text and d.textlength(text + "…", font=f) > maxw:
        text = text[:-1]
    return text + "…"


def draw_card(group, title, day):
    """당근 글쓰기 화면은 세로가 가로의 4/3을 넘으면 잘라 보여 준다 → 항상 900x1200(3:4) 한 장."""
    H, top, foot, gap, side = 1200, 165, 70, 16, 30
    n = len(group)
    cols = 1 if n == 1 else (2 if n <= 4 else 3)
    rows = (n + cols - 1) // cols
    cw = (W - side * 2 - gap * (cols - 1)) // cols
    ch = (H - top - foot - gap * (rows - 1)) // rows
    small = cols == 3
    info = 172 if small else 190
    ph = min(ch - info, int(cw * 1.25))
    used = rows * (ph + info) + gap * (rows - 1)
    y0 = top + (H - top - foot - used) // 2
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 140], fill=ACC)
    d.text((side + 10, 24), title, font=font(BOLD, 40), fill=(255, 255, 255))
    d.text((side + 10, 86), f"{day.month}월 {day.day}일 공고 · 국가동물보호정보시스템", font=font(MED, 24), fill=(255, 236, 220))
    fb, fm, fs = (font(BOLD, 22), font(MED, 18), font(MED, 15)) if small else (font(BOLD, 26), font(MED, 21), font(MED, 17))
    lh = 24 if small else 28
    for k, i in enumerate(group):
        x = side + (k % cols) * (cw + gap)
        y = y0 + (k // cols) * (ph + info + gap)
        d.rounded_rectangle([x, y, x + cw, y + ph + info], radius=18, fill=(255, 255, 255))
        p = whole(photo(i.get("img")), cw, ph)
        mask = Image.new("L", (cw, ph), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw, ph + 30], radius=18, fill=255)
        im.paste(p, (x, y), mask)
        L = label(i)
        tx, ty, mw = x + 12, y + ph + 10, cw - 24
        lines = [(L["l1"], fb, INK), (L["l2"], fm, INK), (L["l3"], fm, INK),
                 (L["l4"].replace("청주시 ", ""), fm, SUB), ((f"공고 ~{md(i.get('ne'))}" if small else f"공고 ~{md(i.get('ne'))} · {i.get('care', '')}"), fm, SUB), (L["l6"], fs, (170, 150, 135))]
        for t, f, c in lines:
            d.text((tx, ty), fit(d, t, f, mw), font=f, fill=c)
            ty += lh + (6 if f is fb else 0)
    t = "잃어버린 아이와 닮았다면 공고번호로 국가동물보호정보시스템에서 확인하세요"
    f = font(MED, 21)
    d.text(((W - d.textlength(t, font=f)) / 2, H - 48), t, font=f, fill=SUB)
    return im


def caption(picked, mode, day):
    n = len(picked)
    where = "충북" if mode == "chungbuk" else "청주"
    when = f"{day.month}/{day.day}"
    ends = sorted(ymd(i["ne"]) for i in picked if ymd(i.get("ne")))
    last = f" · 공고 마감 {ends[0].month}/{ends[0].day}부터" if ends else ""
    title = f"{when} {where} 보호소 새 공고 {n}마리{last}"[:45]
    dogs = sum(1 for i in picked if i.get("up") == "개")
    cats = sum(1 for i in picked if i.get("up") == "고양이")
    kinds = " · ".join(x for x in (f"강아지 {dogs}마리" if dogs else "", f"고양이 {cats}마리" if cats else "") if x)
    body = [
        f"{when} {where} 보호소에",
        f"새로 공고된 아이들이에요.",
        f"{kinds}예요." if kinds else "",
        "",
        "잃어버린 아이와 닮았다면",
        "카드 아래 공고번호로",
        "국가동물보호정보시스템에서",
        "확인해 보세요.",
        "",
        "주변에 아이를 찾는 분이 있다면",
        "이 글을 알려 주세요.",
    ]
    return {"title": title, "body": "\n".join(body)}


def main():
    today = datetime.now(KST).date()
    items = json.load(open(os.path.join(ROOT, "data", "pet_rescue.json"), encoding="utf-8"))["items"]
    picked, title, mode, day = pick(items, today)
    picked = picked[:MAXN]
    ids = [i["id"] for i in picked] + ["v4"]
    os.makedirs(OUT, exist_ok=True)
    meta_path = os.path.join(OUT, "card.json")
    try:
        old = json.load(open(meta_path, encoding="utf-8"))
    except Exception:
        old = {}
    if old.get("date") == today.isoformat() and old.get("ids") == ids and "--force" not in sys.argv:
        print("같은 아이들로 이미 만든 카드가 있어요. 건너뜁니다.")
        return
    for f in os.listdir(OUT):
        if f.startswith("card") and f.endswith(".jpg"):
            os.remove(os.path.join(OUT, f))
    files = []
    for k in range(0, len(picked), PER):
        name = f"card{k // PER + 1}.jpg"
        im = draw_card(picked[k:k + PER], title, day)
        for q in (85, 80, 72, 64):  # PDF 기준 200KB 이하로
            im.save(os.path.join(OUT, name), "JPEG", quality=q, optimize=True)
            if os.path.getsize(os.path.join(OUT, name)) <= 200 * 1024:
                break
        files.append(name)
    meta = {"date": today.isoformat(), "day": day.isoformat(), "mode": mode, "title_card": title, "ids": ids, "files": files,
            "count": len(picked), "updated": datetime.now(KST).strftime("%Y-%m-%d %H:%M")}
    if picked:
        meta.update(caption(picked, mode, day))
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print("카드", len(files), "장 ·", mode, "·", len(picked), "마리")


if __name__ == "__main__":
    main()
