#!/usr/bin/env python3
"""시공 일지 빌더 (Claude 담당).
사용법: log/entries.json 에 항목을 추가한 뒤 저장소 루트에서
    python3 tools/build_log.py
를 실행하면 log/index.html, log/<slug>/index.html, sitemap.xml(시공 일지 부분)이 갱신됩니다.
사진은 img/ 폴더에 넣고 파일명만 적으세요. 없는 사실(동네·원인·가격)은 적지 않습니다.
자세한 형식은 log/TEMPLATE.md 참고. area(동네)·symptom(증상)은 선택 항목입니다."""
import json, html, os, re
from urllib.parse import quote
ANALYTICS = """<!-- analytics: GA4 + Microsoft Clarity -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-EKNFVHNDD5"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-EKNFVHNDD5');
</script>
<script type="text/javascript">
  (function(c,l,a,r,i,t,y){
    c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
  })(window, document, "clarity", "script", "1020g95b3la");
</script>"""  # 메인AI 요청(Issue #3, 2027-01-01) — 메인·가이드와 같은 측정 ID

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://gangnam-electric.github.io/'
TEL, TELD = '07052780328', '070-5278-0328'
FORM = 'https://gangnam-electric.github.io/#photo-form'
E = html.escape
NAV = [('nujeon','누전'),('chadangi','차단기'),('jeongjeon','정전'),('consent','콘센트'),('jomyung','조명'),('check','자가진단'),('log','시공 일지')]
RELATED = {'nujeon':'누전 수리 안내','chadangi':'누전차단기 교체 안내','jeongjeon':'정전 긴급 대처','consent':'콘센트·스위치 교체 안내'}

def head(title, desc, url, img, up, ld):
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="강남누전전기">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}img/{img}">
<meta name="theme-color" content="#082A4E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Do+Hyeon&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<link rel="icon" type="image/png" href="{up}assets/logo.png">
<link rel="stylesheet" href="{up}symptom.css">
<style>.logcard{{display:grid;grid-template-columns:minmax(0,180px) minmax(0,1fr);gap:16px;background:var(--card);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit}}
.logcard img{{width:100%;height:100%;object-fit:cover;aspect-ratio:4/3}}.logcard div{{padding:16px 16px 16px 0}}.logcard time,.meta{{font-size:14px;color:var(--mute)}}
.logcard h3{{margin:4px 0 6px}}.logcard p{{margin:0;color:var(--mute)}}.loglist{{display:grid;gap:14px}}
@media(max-width:600px){{.logcard{{grid-template-columns:minmax(0,1fr)}}.logcard div{{padding:0 16px 16px}}}}
.art{{max-width:760px}}.art h2{{margin-top:32px}}.art figure{{margin:18px 0}}.art img{{width:100%;border-radius:12px;display:block}}.art figcaption{{font-size:14px;color:var(--mute);margin-top:6px}}
.tag{{display:inline-block;background:var(--lime);color:#7a4300;border-radius:999px;padding:3px 12px;font-size:14px;font-weight:700}}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{ANALYTICS}
</head>
<body><p class="svc-notice" style="margin:0;padding:10px 20px;background:#FFF0D2;color:#0B2545;font-size:14px;line-height:1.6;text-align:center;word-break:keep-all">강남누전전기는 전기공사를 하지 않는 연결 서비스입니다. 공사 계약과 시공 책임의 당사자는 연결된 시공업체입니다. <a href="/privacy/" style="color:inherit;text-decoration:underline">개인정보 처리방침</a></p>
<header class="top"><div class="wrap"><a class="logo" href="{up}"><img src="{up}assets/logo.png" alt="강남누전전기 로고">강남누전전기</a><nav class="nav" aria-label="안내">{''.join(f'<a href="{up}{s}/"{" aria-current=\"page\"" if s=="log" else ""}>{n}</a>' for s,n in NAV)}</nav><a class="tcall" href="tel:{TEL}">☎ {TELD}</a></div></header>
'''

def foot():
    return f'''<section class="band"><div class="wrap"><h2>비슷한 증상이면 사진 한 장 보내주세요</h2><p>증상을 남기시면 시공업체를 연결해 드려요 · 24시간 연중무휴</p>
<div class="cta"><a class="btn p" href="tel:{TEL}">AI 상담원 전화 {TELD}</a><a class="btn s" href="{FORM}">사진 한 장 남기기</a></div></div></section>
<footer><div class="wrap"><strong>강남누전전기</strong> · 서울 강남구 삼성동 · 24시간 연중무휴 · AI 상담원 전화 {TELD}</div></footer>
<div class="bar"><a class="btn p" href="tel:{TEL}">☎ AI 상담원 전화</a><a class="btn s" href="{FORM}">사진 남기기</a></div>
</body>
</html>'''

def crumb(*items):
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(items)]}

def meta_desc(e):
    # 화면 요약(summary)은 그대로 두고, 검색 결과용 설명만 확인된 사실(요약·동네·연락 방법)로 보강
    area = f" ({e['area']})" if e.get('area') else ""
    return f"{e['summary']}{area} 실제 {e['category']} 현장 기록이에요. 비슷한 증상이면 사진 한 장을 홈페이지 폼으로 남기거나 AI 상담원 070-5278-0328로 전화해 주세요."

def entry_page(e):
    url = f'{BASE}log/{e["slug"]}/'
    title = f'[시공 일지] {e["title"]} | 강남누전전기'
    art = {"@type":"Article","headline":e['title'],"description":e['summary'],
          "datePublished":e['date'],"dateModified":e['date'],"image":[BASE+'img/'+p[0] for p in e['photos']],
          "author":{"@type":"Organization","name":"강남누전전기","url":BASE},
          "publisher":{"@type":"Organization","name":"강남누전전기","logo":{"@type":"ImageObject","url":BASE+'assets/logo.png'}},
          "mainEntityOfPage":url}
    ld = {"@context":"https://schema.org","@graph":[art, crumb(("강남누전전기",BASE),("시공 일지",BASE+"log/"),(e['title'],url))]}
    figs = iter(e['photos'])
    parts = []
    for i,(h,t) in enumerate(e['body']):
        parts.append(f'<h2>{E(h)}</h2><p>{E(t)}</p>')
        f = next(figs, None)
        if f: parts.append(f'<figure><img src="../../img/{f[0]}" alt="강남누전전기 시공 일지 - {E(e["title"])}: {E(f[1])}" loading="{"eager" if i==0 else "lazy"}" decoding="async"><figcaption>{E(f[1])}</figcaption></figure>')
    for f in figs:
        parts.append(f'<figure><img src="../../img/{f[0]}" alt="강남누전전기 시공 일지 - {E(e["title"])}: {E(f[1])}" loading="lazy" decoding="async"><figcaption>{E(f[1])}</figcaption></figure>')
    rel = e.get('related')
    rel_html = f'<p style="margin-top:28px"><a class="btn" style="border:2px solid var(--g);color:var(--g)" href="../../{rel}/">{E(RELATED.get(rel,"증상별 안내"))} 보기</a></p>' if rel else ''
    return head(title, meta_desc(e), url, e['photos'][0][0], '../../', ld) + f'''<section class="hero"><div class="wrap">
<div class="crumb"><a href="../../">강남누전전기 홈</a> › <a href="../">시공 일지</a></div>
<span class="tag">{E(e["category"])}</span>
<h1 style="margin-top:10px">{E(e["title"])}</h1><p>{E(e["summary"])}</p>
<p class="meta" style="color:var(--lime)"><time datetime="{e["date"]}">{e["date"].replace("-",".")}</time> 기록{(" · " + E(e["area"])) if e.get("area") else ""}</p>{('<p style="color:#fff"><strong>증상</strong> · ' + E(e["symptom"]) + '</p>') if e.get("symptom") else ""}
</div></section>
<section><div class="wrap art">{"".join(parts)}{rel_html}
<p style="margin-top:28px"><a href="../">← 시공 일지 전체 보기</a></p></div></section>
''' + foot()

def index_page(entries):
    url = BASE + 'log/'
    ld = {"@context":"https://schema.org","@graph":[{"@type":"CollectionPage","name":"강남누전전기 시공 일지","url":url,
          "hasPart":[{"@type":"Article","headline":e['title'],"url":f'{BASE}log/{e["slug"]}/',"datePublished":e['date']} for e in entries]},
          crumb(("강남누전전기",BASE),("시공 일지",url))]}
    cards = ''.join(f'''<a class="logcard" href="{e["slug"]}/"><img src="../img/{e["photos"][0][0]}" alt="{E(e["title"])} 시공 사진" loading="lazy" decoding="async"><div><time datetime="{e["date"]}">{e["date"].replace("-",".")}</time> · {E(e["category"])}<h3>{E(e["title"])}</h3><p>{E(e["summary"])}</p></div></a>''' for e in entries)
    return head('시공 일지 | 강남누전전기 실제 현장 기록', '실제 누전·차단기·콘센트·배선 현장을 사진과 함께 기록합니다. 비슷한 증상이 있다면 참고해 보세요.', url, entries[0]['photos'][0][0], '../', ld) + f'''<section class="hero"><div class="wrap">
<div class="crumb"><a href="../">강남누전전기 홈</a> › 시공 일지</div>
<h1>시공 일지</h1><p>현장 사진과 작업 내용을 기록해요. 어떤 증상이었고 어떻게 고쳤는지, 비슷한 고민이 있는 분께 참고가 되도록 남깁니다.</p>
</div></section>
<section><div class="wrap"><div class="loglist">{cards}</div></div></section>
''' + foot()

def latest_fragment(entries, n=3):
    """메인 index.html에 붙일 '최신 시공 일지' 조각. 메인AI가 <!-- latest:start -->~<!-- latest:end --> 사이에 통째로 붙여 넣음.
    경로는 사이트 루트 기준(/log/, /img/). 스타일은 .ge-latest 안에서만 적용."""
    css = (".ge-latest{padding:56px 0;background:#F4F6F9}.ge-latest .ge-wrap{max-width:1100px;margin:0 auto;padding:0 20px}"
           ".ge-latest h2{margin:0 0 6px;color:#082A4E}.ge-latest .ge-sub{margin:0 0 20px;color:#4B5563}"
           ".ge-latest .ge-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:14px}"
           ".ge-latest .ge-card{display:block;background:#fff;border-radius:14px;overflow:hidden;text-decoration:none;color:#111827;box-shadow:0 1px 3px rgba(8,42,78,.08)}"
           ".ge-latest .ge-card img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}"
           ".ge-latest .ge-card div{padding:14px 16px}.ge-latest time{font-size:13px;color:#4B5563}"
           ".ge-latest h3{margin:4px 0 6px;font-size:18px;color:#082A4E}.ge-latest .ge-card p{margin:0;font-size:14px;color:#4B5563}"
           ".ge-latest .ge-more{display:inline-block;margin-top:18px;font-weight:700;color:#F58A07;text-decoration:none}"
           ".ge-latest a:focus-visible{outline:3px solid #F58A07;outline-offset:2px}")
    cards = ''.join(f'<a class="ge-card" href="/log/{e["slug"]}/"><img src="/img/{e["photos"][0][0]}" alt="{E(e["title"])} 시공 사진" loading="lazy" decoding="async"><div><time datetime="{e["date"]}">{e["date"].replace("-",".")} · {E(e["category"])}</time><h3>{E(e["title"])}</h3><p>{E(e["summary"])}</p></div></a>' for e in entries[:n])
    return (f'<!-- latest:start (tools/build_log.py 자동 생성, 직접 수정 금지) -->\n<style>{css}</style>\n'
            f'<section class="ge-latest" aria-labelledby="ge-latest-h"><div class="ge-wrap"><h2 id="ge-latest-h">최근 시공 일지</h2>'
            f'<p class="ge-sub">현장 사진과 작업 내용을 기록해요.</p><div class="ge-grid">{cards}</div>'
            f'<a class="ge-more" href="/log/">시공 일지 전체 보기 →</a></div></section>\n<!-- latest:end -->\n')

def update_sitemap(entries):
    p = os.path.join(ROOT, 'sitemap.xml')
    s = open(p, encoding='utf-8').read()
    s = re.sub(r'\s*<!-- log:start -->.*?<!-- log:end -->', '', s, flags=re.S)
    urls = [('log/', max(e['date'] for e in entries))] + [(f'log/{e["slug"]}/', e['date']) for e in entries]
    block = '\n  <!-- log:start -->\n' + ''.join(f'  <url>\n    <loc>{BASE}{u}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>\n' for u,d in urls) + '  <!-- log:end -->\n'
    s = s.replace('</urlset>', block + '</urlset>')
    open(p, 'w', encoding='utf-8').write(s)

entries = json.load(open(os.path.join(ROOT, 'log', 'entries.json'), encoding='utf-8'))
entries.sort(key=lambda e: e['date'], reverse=True)
for e in entries:
    for f,_ in e['photos']:
        assert os.path.exists(os.path.join(ROOT, 'img', f)), f'사진 없음: img/{f}'
    d = os.path.join(ROOT, 'log', e['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(entry_page(e))
open(os.path.join(ROOT, 'log', 'index.html'), 'w', encoding='utf-8').write(index_page(entries))
open(os.path.join(ROOT, 'log', 'latest.html'), 'w', encoding='utf-8').write(latest_fragment(entries))
update_sitemap(entries)
print('시공 일지', len(entries), '건 생성')
