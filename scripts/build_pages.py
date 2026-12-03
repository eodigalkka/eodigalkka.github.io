"""검색용 개별 페이지 만들기.

data/*.json(소아과·약국·예방접종 위탁의료기관·도서관/체험 프로그램)으로
곳마다·행사마다 검색에 걸리는 정적 페이지를 p/ 아래에 만들고 sitemap.xml을 다시 씁니다.
- 내용이 바뀐 파일만 다시 씁니다(30분마다 도는데 커밋이 커지지 않게).
- 자리 수처럼 자주 바뀌는 숫자는 넣지 않습니다(사이트 본문에서 실시간으로 봄).
- 더 이상 데이터에 없는 페이지는 지웁니다.
"""
import html, json, os, re
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
SITE = "https://eodigalkka.github.io"
CAFE = "https://cafe.daangn.com/eodigalkkacheon"
GU = {"상당구": "sangdang", "서원구": "seowon", "흥덕구": "heungdeok", "청원구": "cheongwon"}
DAYS = ["월", "화", "수", "목", "금", "토", "일", "공휴일"]
LD_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

written, keep = 0, set()


def e(s):
    return html.escape(str(s or ""), quote=True)


def load(name):
    try:
        return json.load(open(f"data/{name}.json", encoding="utf-8"))
    except Exception:
        return {"items": []}


def day(s):
    return str(s or "")[:10]


def addr_short(a):
    a = re.sub(r"^충청북도\s*", "", str(a or ""))
    a = re.sub(r"-0(?=[,\s]|$)", "", a)
    return re.sub(r"\s+", " ", a).strip()


def dong(a):
    m = re.search(r"\(([가-힣0-9]+(?:동|읍|면|리|가))", str(a or ""))
    return m.group(1) if m else ""


def put(path, body):
    """내용이 같으면 쓰지 않음"""
    global written
    keep.add(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        if open(path, encoding="utf-8").read() == body:
            return
    except FileNotFoundError:
        pass
    open(path, "w", encoding="utf-8").write(body)
    written += 1


CSS = """body{margin:0;background:#eef2f0;color:#1c2632;font:16px/1.6 'Noto Sans KR',system-ui,sans-serif}
header{background:#174e3c;color:#fff;padding:14px 18px}header a{color:#fff;text-decoration:none;font-weight:700}
main{max-width:640px;margin:0 auto;padding:16px}h1{font-size:22px;line-height:1.35;margin:6px 0 4px}
.sub{color:#5d6873;font-size:14px;margin:0 0 14px}.card{background:#fff;border-radius:14px;padding:16px;margin:0 0 12px}
table{border-collapse:collapse;width:100%}td{padding:6px 4px;border-bottom:1px solid #e6ebe8}td:first-child{width:70px;color:#5d6873}
tr.today td{font-weight:700;color:#1f7a55}.badge{display:inline-block;background:#1f7a55;color:#fff;border-radius:8px;padding:1px 8px;font-size:13px}
.btns a{display:inline-block;margin:6px 6px 0 0;padding:9px 14px;border-radius:10px;background:#eef2f0;color:#1c2632;text-decoration:none;font-weight:700;font-size:14px}
.btns a.main{background:#c8323c;color:#fff}ul.l{list-style:none;padding:0;margin:0}ul.l li{padding:9px 0;border-bottom:1px solid #e6ebe8}
ul.l a{color:#174e3c;font-weight:700;text-decoration:none}.m{color:#5d6873;font-size:14px}.src{color:#5d6873;font-size:13px}
.cta{display:block;background:#fff4e5;border:1.5px solid #f3c27a;border-radius:14px;padding:12px 14px;color:#6b3d00;text-decoration:none;margin:12px 0}
h2{font-size:17px;margin:4px 0 8px}"""

NOW_JS = """<script>(function(){var el=document.getElementById('now');if(!el)return;var h=JSON.parse(el.dataset.h);var d=new Date(),i=(d.getDay()+6)%7,
t=('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2),x=h[i];var r=document.querySelectorAll('tr[data-i]');r.forEach(function(tr){if(+tr.dataset.i===i)tr.className='today'});
if(x&&!(x[0]==='00:00'&&x[1]==='24:00')){var o=x[1]>x[0]?(t>=x[0]&&t<x[1]):(t>=x[0]||t<x[1]);el.innerHTML=o?'<span class="badge">지금 '+el.dataset.w+' 중</span> 오늘 '+x[0]+' ~ '+x[1]:'지금은 '+el.dataset.w+' 시간이 아니에요 · 오늘 '+x[0]+' ~ '+x[1]}
else el.textContent=x?'오늘 등록 시간이 0시~24시로 되어 있어 전화로 확인이 필요해요':'오늘은 '+el.dataset.off+'이에요 (등록 기준)'})();</script>"""


def page(path, title, desc, body, canon, ld=None, crumbs=""):
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    put(path, f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}{canon}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{canon}">
<meta property="og:image" content="{SITE}/og4.png"><link rel="icon" href="/favicon.png">{ldj}<style>{CSS}</style></head>
<body><header><a href="/">🐻 어디갈까청주</a></header><main>{crumbs}{body}
<a class="cta" href="{CAFE}" target="_blank" rel="noopener"><b>⏰ 도서관·체험 접수 전날, 당근 카페에서 먼저 알려 드려요</b><br><span class="m">당근 카페 '어디갈까청주' 가입하기 ↗</span></a>
<p class="src"><a href="/">어디갈까청주 처음 화면</a> · <a href="/p/">지역별 목록</a></p></main>{NOW_JS}</body></html>""")


def hours_table(h, off):
    rows = "".join(f'<tr data-i="{i}"><td>{DAYS[i]}</td><td>{e(x[0]) + " ~ " + e(x[1]) if x else off}</td></tr>' for i, x in enumerate(h))
    return f"<table>{rows}</table>"


def ld_hours(h):
    out = []
    for i, x in enumerate(h[:7]):
        if x and not (x[0] == "00:00" and x[1] == "24:00"):
            out.append({"@type": "OpeningHoursSpecification", "dayOfWeek": LD_DAYS[i], "opens": x[0], "closes": x[1]})
    return out


def btns(name, addr, tel):
    q = name + " " + " ".join(addr_short(addr).split(" ")[:3])
    t = re.sub(r"\D", "", tel or "")
    b = f'<a class="main" href="tel:{t}">전화하기</a>' if t else ""
    return (f'<div class="btns">{b}<a href="https://map.naver.com/p/search/{e(q)}" target="_blank" rel="noopener">네이버 지도</a>'
            f'<a href="https://map.kakao.com/link/search/{e(name)}" target="_blank" rel="noopener">카카오맵</a></div>')


def main():
    cl, ph, vc = load("clinic"), load("pharmacy"), load("vaccine")
    lb, tk, ln = load("library"), load("ticket"), load("libnotice")
    urls = []
    tel = lambda s: re.sub(r"\D", "", s or "")
    cl_by_tel = {tel(c["tel"]): c for c in cl["items"] if tel(c.get("tel"))}
    vc_by_clinic = {}
    for v in vc["items"]:
        c = cl_by_tel.get(tel(v.get("tel")))
        if c:
            vc_by_clinic[c["id"]] = v

    # ---------- 소아과·병원 ----------
    for c in cl["items"]:
        gu, dn = c.get("gu", ""), dong(c["addr"])
        kind = "소아청소년과" if c.get("ped") else "소아청소년과 진료 병·의원"
        v = vc_by_clinic.get(c["id"])
        extra = []
        if c.get("sat"): extra.append("토요일")
        if c.get("sun"): extra.append("일요일")
        if c.get("late"): extra.append("평일 저녁 8시 이후")
        title = f"{c['name']} 진료시간 · 청주 {gu}{(' ' + dn) if dn else ''} {kind} | 어디갈까청주"
        desc = (f"청주 {gu} {c['name']} 요일별 진료시간" + (f"({', '.join(extra)} 진료)" if extra else "") +
                f", 주소, 전화번호." + (" 어린이 국가예방접종 위탁의료기관" + (", 독감 무료접종" if v and v.get("flu") else "") + "." if v else "") +
                " 공공데이터 기준이며 가기 전 전화로 확인해 주세요.")
        vb = ""
        if v:
            vb = (f'<div class="card"><h2>💉 어린이 국가예방접종 위탁의료기관</h2><p class="m">{"독감 무료접종 하는 곳 · " if v.get("flu") else ""}'
                  f'국가예방접종 {len(v.get("vcn", []))}종</p><p class="m">{e(" · ".join(v.get("vcn", [])))}</p>'
                  f'<p class="src">출처: {e(vc.get("source"))} · {day(vc.get("updated"))} 기준 · 백신 재고는 병원마다 달라 전화 확인</p></div>')
        body = (f'<h1>{e(c["name"])} 진료시간</h1><p class="sub">청주 {e(gu)} · {e(c.get("kind", ""))} · {e(kind)}</p>'
                f'<div class="card"><p id="now" data-w="진료" data-off="휴진" data-h=\'{e(json.dumps(c["hours"]))}\'></p>{hours_table(c["hours"], "휴진")}'
                f'<p class="m">📍 {e(addr_short(c["addr"]))}<br>📞 {e(c.get("tel"))}</p>{btns(c["name"], c["addr"], c.get("tel"))}</div>{vb}'
                f'<div class="card"><p class="src">출처: {e(cl.get("source"))} · {day(cl.get("updated"))} 기준 등록 진료시간<br>'
                f'점심시간·임시 휴진은 반영되지 않아요. 접수는 보통 마감 30분 전에 끝나요. 가기 전 전화로 확인해 주세요.<br>'
                f'응급 상황이면 바로 119로 전화해 주세요.</p><div class="btns"><a href="/p/ped-{GU.get(gu, "all")}.html">{e(gu)} 소아과 전체</a>'
                f'<a href="/#sick">지금 진료 중인 소아과 보기</a></div></div>')
        ld = {"@context": "https://schema.org", "@type": "MedicalClinic", "name": c["name"], "telephone": c.get("tel"),
              "address": {"@type": "PostalAddress", "streetAddress": addr_short(c["addr"]), "addressLocality": "청주시", "addressRegion": "충청북도", "addressCountry": "KR"},
              "medicalSpecialty": "Pediatric", "openingHoursSpecification": ld_hours(c["hours"])}
        u = f"/p/h/{c['id']}.html"
        page("." + u, title, desc, body, u, ld)
        urls.append(u)

    # ---------- 약국 ----------
    for p in ph["items"]:
        gu, dn = p.get("gu", ""), dong(p["addr"])
        tags = [t for t, k in (("일요일", "sun"), ("공휴일", "hol"), ("밤 9시 이후", "late")) if p.get(k)]
        title = f"{p['name']} 영업시간 · 청주 {gu}{(' ' + dn) if dn else ''} 약국{(' (' + '·'.join(tags) + ')') if tags else ''} | 어디갈까청주"
        desc = f"청주 {gu} {p['name']} 요일별 영업시간" + (f"({', '.join(tags)} 영업)" if tags else "") + ", 주소, 전화번호. 국립중앙의료원 공공데이터 기준이며 가기 전 전화로 확인해 주세요."
        body = (f'<h1>{e(p["name"])} 영업시간</h1><p class="sub">청주 {e(gu)} 약국' + (f' · {e("·".join(tags))} 영업' if tags else "") + '</p>'
                f'<div class="card"><p id="now" data-w="영업" data-off="휴무" data-h=\'{e(json.dumps(p["hours"]))}\'></p>{hours_table(p["hours"], "휴무")}'
                f'<p class="m">📍 {e(addr_short(p["addr"]))}<br>📞 {e(p.get("tel"))}</p>{btns(p["name"], p["addr"], p.get("tel"))}</div>'
                f'<div class="card"><p class="src">출처: {e(ph.get("source"))} · {day(ph.get("updated"))} 기준 등록 영업시간<br>'
                f'휴무·변경이 있을 수 있어요. 명절 당번 약국은 응급의료포털 E-Gen에서 확인해 주세요.</p>'
                f'<div class="btns"><a href="/p/pharmacy-{GU.get(gu, "all")}.html">{e(gu)} 약국 전체</a><a href="/#sick-ph">지금 여는 약국 보기</a></div></div>')
        ld = {"@context": "https://schema.org", "@type": "Pharmacy", "name": p["name"], "telephone": p.get("tel"),
              "address": {"@type": "PostalAddress", "streetAddress": addr_short(p["addr"]), "addressLocality": "청주시", "addressRegion": "충청북도", "addressCountry": "KR"},
              "openingHoursSpecification": ld_hours(p["hours"])}
        u = f"/p/ph/{p['id']}.html"
        page("." + u, title, desc, body, u, ld)
        urls.append(u)

    # ---------- 예방접종 (소아과 페이지와 겹치지 않는 곳만) ----------
    matched_tel = {tel(v["tel"]) for v in vc_by_clinic.values()}
    for v in vc["items"]:
        if tel(v.get("tel")) in matched_tel:
            continue
        gu, dn = v.get("gu", ""), dong(v["addr"])
        title = f"{v['name']} 어린이 국가예방접종 · 청주 {gu}{(' ' + dn) if dn else ''}{' 독감 무료접종' if v.get('flu') else ''} | 어디갈까청주"
        desc = f"청주 {gu} {v['name']}에서 맞을 수 있는 어린이 국가예방접종 {len(v.get('vcn', []))}종" + (" (독감 포함)" if v.get("flu") else "") + ", 주소, 전화번호. 질병관리청 공공데이터 기준."
        body = (f'<h1>{e(v["name"])} 어린이 국가예방접종</h1><p class="sub">청주 {e(gu)} · 국가예방접종 위탁의료기관</p>'
                f'<div class="card"><h2>💉 접종 가능한 국가예방접종 {len(v.get("vcn", []))}종</h2><p class="m">{e(" · ".join(v.get("vcn", [])))}</p>'
                f'<p class="m">📍 {e(addr_short(v["addr"]))}' + (f'<br>📞 {e(v.get("tel"))}' if v.get("tel") else "") + f'</p>{btns(v["name"], v["addr"], v.get("tel"))}</div>'
                f'<div class="card"><p class="src">출처: {e(vc.get("source"))} · {day(vc.get("updated"))} 기준<br>백신 재고는 병원마다 달라요. 가기 전 전화로 접종 가능 여부를 확인해 주세요.</p>'
                f'<div class="btns"><a href="/p/vaccine-{GU.get(gu, "all")}.html">{e(gu)} 예방접종 병원 전체</a><a href="/#sick-vc">예방접종 안내 보기</a></div></div>')
        u = f"/p/v/{v['id']}.html"
        page("." + u, title, desc, body, u)
        urls.append(u)

    # ---------- 구별 목록 ----------
    def li(href, name, meta):
        return f'<li><a href="{href}">{e(name)}</a><div class="m">{meta}</div></li>'

    def today_txt(h):
        return " · ".join(f"{DAYS[i]} {h[i][0]}~{h[i][1]}" for i in (5, 6) if h[i]) or "주말 휴무"

    for gu, slug in GU.items():
        L = sorted([c for c in cl["items"] if c.get("gu") == gu], key=lambda c: (not c.get("ped"), c["name"]))
        mk = lambda A: "".join(li(f"/p/h/{c['id']}.html", c["name"], e(dong(c["addr"])) + " · " + e(today_txt(c["hours"])) +
                                  (" · 💉예방접종" if c["id"] in vc_by_clinic else "")) for c in A)
        Pd = [c for c in L if c.get("ped")]; Ot = [c for c in L if not c.get("ped")]
        sat = sum(1 for c in Pd if c.get("sat")); sun = sum(1 for c in Pd if c.get("sun"))
        page(f"./p/ped-{slug}.html", f"청주 {gu} 소아청소년과 진료시간 {len(Pd)}곳 (토요일 {sat}곳·일요일 {sun}곳) | 어디갈까청주",
             f"청주 {gu} 소아청소년과 {len(Pd)}곳의 요일별 진료시간. 토요일 진료 {sat}곳, 일요일 진료 {sun}곳. 소아청소년과 진료과목이 있는 다른 병·의원 {len(Ot)}곳도 함께 정리. 공공데이터 기준.",
             f'<h1>청주 {e(gu)} 소아청소년과 진료시간</h1><p class="sub">소아청소년과 {len(Pd)}곳 · 토요일 {sat}곳 · 일요일 {sun}곳 · {day(cl.get("updated"))} 기준</p>'
             f'<div class="card"><h2>🏥 소아청소년과·아동병원</h2><ul class="l">{mk(Pd)}</ul></div>'
             f'<div class="card"><h2>소아청소년과 진료과목이 등록된 다른 병·의원 {len(Ot)}곳</h2><p class="m">내과·가정의학과 등이에요. 아이 진료 가능 여부는 전화로 확인해 주세요.</p><ul class="l">{mk(Ot)}</ul></div>'
             f'<div class="btns"><a class="main" href="/#sick">지금 진료 중인 곳만 보기</a></div>',
             f"/p/ped-{slug}.html")
        urls.append(f"/p/ped-{slug}.html")
        P = sorted([p for p in ph["items"] if p.get("gu") == gu], key=lambda p: (not p.get("sun"), not p.get("late"), p["name"]))
        items = "".join(li(f"/p/ph/{p['id']}.html", p["name"], e(dong(p["addr"])) + " · " +
                           e("·".join(t for t, k in (("일요일", "sun"), ("공휴일", "hol"), ("밤 9시 이후", "late")) if p.get(k)) or "평일·토요일")) for p in P)
        sun = sum(1 for p in P if p.get("sun")); late = sum(1 for p in P if p.get("late"))
        page(f"./p/pharmacy-{slug}.html", f"청주 {gu} 일요일·밤 약국 {len(P)}곳 영업시간 | 어디갈까청주",
             f"청주 {gu} 늦게까지·휴일에 여는 약국 {len(P)}곳. 일요일 영업 {sun}곳, 평일 밤 9시 이후 {late}곳. 국립중앙의료원 공공데이터 기준.",
             f'<h1>청주 {e(gu)} 일요일·밤 약국</h1><p class="sub">{len(P)}곳 · 일요일 {sun}곳 · 밤 9시 이후 {late}곳 · {day(ph.get("updated"))} 기준</p>'
             f'<div class="card"><ul class="l">{items}</ul></div><div class="btns"><a class="main" href="/#sick-ph">지금 여는 약국만 보기</a></div>',
             f"/p/pharmacy-{slug}.html")
        urls.append(f"/p/pharmacy-{slug}.html")
        V = sorted([v for v in vc["items"] if v.get("gu") == gu], key=lambda v: (not re.search("소아|아동|어린이", v["name"]), not v.get("flu"), v["name"]))

        def vhref(v):
            c = cl_by_tel.get(tel(v.get("tel")))
            return f"/p/h/{c['id']}.html" if c and c["id"] in vc_by_clinic else f"/p/v/{v['id']}.html"
        items = "".join(li(vhref(v), v["name"], e(dong(v["addr"])) + (" · 독감 무료접종" if v.get("flu") else "") + f" · {len(v.get('vcn', []))}종") for v in V)
        flu = sum(1 for v in V if v.get("flu"))
        page(f"./p/vaccine-{slug}.html", f"청주 {gu} 어린이 예방접종·독감 무료접종 병원 {len(V)}곳 | 어디갈까청주",
             f"청주 {gu} 어린이 국가예방접종 위탁의료기관 {len(V)}곳, 독감 무료접종 {flu}곳. 질병관리청 공공데이터 기준.",
             f'<h1>청주 {e(gu)} 어린이 예방접종 병원</h1><p class="sub">{len(V)}곳 · 독감 무료접종 {flu}곳 · {day(vc.get("updated"))} 기준</p>'
             f'<div class="card"><ul class="l">{items}</ul></div><div class="btns"><a class="main" href="/#sick-vc">무료 접종 대상 안내 보기</a></div>',
             f"/p/vaccine-{slug}.html")
        urls.append(f"/p/vaccine-{slug}.html")

    # ---------- 도서관·체험 프로그램 ----------
    today = datetime.now(KST).strftime("%Y-%m-%d")
    iso = lambda s: re.sub(r"[./]", "-", day(s))
    progs = []
    for src, d, label in ((lb, "lib", "청주시 시립도서관 프로그램 신청"), (tk, "tk", "청주시 통합예약시스템")):
        for x in src.get("items", []):
            end = iso(x.get("end"))
            if not end or end < today:
                continue
            progs.append((x, label))
    for x, label in progs:
        lib = x.get("lib", "")
        libn = {"기적": "청주기적의도서관"}.get(lib) or (lib if lib.endswith(("도서관", "관", "센터", "장", "터")) else lib + "도서관")
        title = re.sub(r"\s+", " ", x["title"]).strip()
        st, en = iso(x.get("start")), iso(x.get("end"))
        when = st if st == en else f"{st} ~ {en}"
        rs = iso(x.get("regStart"))
        reg = ""
        ok = False
        try:  # 접수일이 수업 전 120일 안쪽일 때만 표시 (원문 연도 오기 방지)
            gap = (datetime.strptime(st, "%Y-%m-%d") - datetime.strptime(rs, "%Y-%m-%d")).days
            ok = 0 <= gap <= 120
        except ValueError:
            pass
        if ok:
            reg = f'{e(x.get("regStart"))} ~ {e(x.get("regEnd"))}'
        rows = [("일시", when + " " + str(x.get("time", ""))), ("대상", x.get("target")), ("장소", (libn + " " + (x.get("place") or "")).strip()),
                ("비용", x.get("fee") or "신청 페이지 확인"), ("접수", reg)]
        tb = "".join(f"<tr><td>{k}</td><td>{e(v)}</td></tr>" for k, v in rows if v)
        u = f"/p/e/{x['id']}.html"
        page("." + u, f"{title} · {libn} {st[5:7].lstrip('0')}월 아이 프로그램 | 어디갈까청주",
             f"{libn} '{title}' 일정 {when}, 대상 {x.get('target', '')}. 접수 현황과 신청은 공식 페이지에서 확인하세요. 출처: {label}.",
             f'<h1>{e(title)}</h1><p class="sub">청주 {e(libn)} · {e(when)}</p><div class="card"><table>{tb}</table>'
             f'<div class="btns"><a class="main" href="{e(x.get("link"))}" target="_blank" rel="noopener">공식 신청 페이지 ↗</a><a href="/">달력에서 다른 행사 보기</a></div></div>'
             f'<div class="card"><p class="src">출처: {e(label)} · 자동 수집 · 남은 자리와 접수 상태는 수시로 바뀌니 공식 페이지에서 확인해 주세요.</p></div>',
             u)
        urls.append(u)
    for x in ln.get("items", []):
        if x.get("end", "") < today:
            continue
        info = x.get("info", {})
        when = x["start"] if x["start"] == x["end"] else f'{x["start"]} ~ {x["end"]}'
        lib = x.get("lib") or "청주시립도서관"
        rows = [("일시", info.get("when") or when), ("대상", info.get("target")), ("장소", info.get("place")), ("참여", info.get("how")), ("비용", info.get("fee"))]
        tb = "".join(f"<tr><td>{k}</td><td>{e(v)}</td></tr>" for k, v in rows if v)
        u = f"/p/e/{x['id']}.html"
        page("." + u, f"{x['title']} · {lib} {when[5:7].lstrip('0')}월 행사 | 어디갈까청주",
             f"{lib} '{x['title']}' {when}. {info.get('target', '')} 청주시립도서관 공지사항 기준.",
             f'<h1>{e(x["title"])}</h1><p class="sub">청주 {e(lib)} · {e(when)}</p><div class="card"><table>{tb}</table>'
             f'<div class="btns"><a class="main" href="{e(x.get("link"))}" target="_blank" rel="noopener">도서관 공지 보기 ↗</a><a href="/">달력에서 다른 행사 보기</a></div></div>'
             f'<div class="card"><p class="src">출처: 청주시 시립도서관 공지사항 · 자동 수집 · 날짜는 공지에서 꼭 다시 확인해 주세요.</p></div>', u)
        urls.append(u)

    # ---------- 목록의 목록 ----------
    ev_list = []
    for x, label in progs:
        ev_list.append((iso(x.get("start")), f"/p/e/{x['id']}.html", re.sub(r"\s+", " ", x["title"]).strip(), x.get("lib", "")))
    for x in ln.get("items", []):
        if x.get("end", "") >= today:
            ev_list.append((x["start"], f"/p/e/{x['id']}.html", x["title"], x.get("lib", "")))
    ev_list.sort()
    evs = "".join(li(u, t, e(s) + " · " + e(l)) for s, u, t, l in ev_list)
    hub = "".join(f'<li><a href="/p/ped-{s}.html">청주 {g} 소아과 진료시간</a></li><li><a href="/p/pharmacy-{s}.html">청주 {g} 일요일·밤 약국</a></li>'
                  f'<li><a href="/p/vaccine-{s}.html">청주 {g} 어린이 예방접종 병원</a></li>' for g, s in GU.items())
    page("./p/index.html", "청주 아이 소아과·약국·예방접종·도서관 프로그램 지역별 목록 | 어디갈까청주",
         "청주 4개 구의 소아과 진료시간, 일요일·밤 약국, 어린이 예방접종 병원, 이번 달 도서관·체험 프로그램을 한곳에 모았어요.",
         f'<h1>청주 지역별 목록</h1><p class="sub">소아과·약국·예방접종 병원·아이 프로그램</p><div class="card"><ul class="l">{hub}</ul></div>'
         f'<div class="card"><h2>📅 다가오는 도서관·체험 프로그램</h2><ul class="l">{evs}</ul></div>', "/p/")
    urls.append("/p/")

    # ---------- 오래된 페이지 지우기 + 사이트맵 ----------
    for root, _, files in os.walk("./p"):
        for f in files:
            path = os.path.join(root, f)
            if path not in keep:
                os.remove(path)
                print("removed", path)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
          f"<url><loc>{SITE}/</loc><changefreq>hourly</changefreq><priority>1.0</priority></url>", f"<url><loc>{SITE}/sick/</loc></url>", f"<url><loc>{SITE}/gift/</loc></url>"]
    sm += [f"<url><loc>{SITE}{u}</loc></url>" for u in urls]
    sm.append("</urlset>")
    body = "\n".join(sm) + "\n"
    try:
        old = open("sitemap.xml", encoding="utf-8").read()
    except FileNotFoundError:
        old = ""
    if old != body:
        open("sitemap.xml", "w", encoding="utf-8").write(body)
    print("pages", len(urls), "written", written)


if __name__ == "__main__":
    main()
