# 증상·서비스별 안내 페이지 생성기 (Claude 담당). 실행: python3 tools/build_pages.py
import json, html, os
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

BASE='https://gangnam-electric.github.io/'
TEL='07052780328'; TELD='070-5278-0328'
FORM='../#photo-form'
E=html.escape
PAGES=[
 dict(slug='nujeon',svc='누전 수리',h1='강남 누전, 점검할 업체를 연결해요',
  title='강남 누전 수리 24시 | 누전 원인 찾기·절연 측정 - 강남누전전기',
  desc='강남·서초·서대문 누전 수리. 차단기가 떨어지거나 찌릿한 느낌이 들 때 회로별 절연 측정으로 누전 지점을 찾고 필요한 부분만 고칩니다. 24시간 AI 상담원 전화 070-5278-0328.',
  lead='차단기가 자꾸 떨어지거나 물 묻은 손으로 만졌을 때 찌릿했다면 전기가 어딘가로 새고 있을 수 있어요. 어느 회로와 기기에서 새는지는 연결된 시공업체가 계측기로 점검해요.',
  sym=[('차단기가 자꾸 떨어져요','특정 시간이나 특정 기기를 켤 때, 또는 아무 이유 없이 누전차단기가 내려가요.'),('비 오는 날만 떨어져요','습기·결로가 배선이나 외부 콘센트로 스며들면 비 오는 날에만 누전이 생기기도 해요.'),('만졌을 때 찌릿해요','세탁기·싱크대·욕실 기기 표면에서 찌릿한 느낌이 들면 사용을 멈추고 바로 연락 주세요.'),('전기요금이 이상하게 늘었어요','눈에 띄는 고장이 없어도 새는 전기가 요금으로 나타날 수 있어요.')],
  cause=['습기·결로가 스며든 배선이나 콘센트','오래되어 피복이 갈라진 전선','세탁기·온수기·전열기 같은 가전 내부 고장','물이 튀는 곳에 설치된 일반 콘센트'],
  steps=['회로별로 차단기를 나눠 어느 회로인지 좁혀요','시공업체가 절연저항계로 회로·기기별 상태를 측정해요','업체가 원인을 확인하고 견적을 안내해요','견적을 듣고 결정하면 업체가 공사해요'],
  imgs=[('06-ceiling-exposed-wiring-before.jpg','천장 노출 배선 점검 전 현장'),('09-old-outlet-box-replacement.jpg','그을린 콘센트 박스 교체')],
  faq=[('누전이면 차단기를 계속 올려도 되나요?','올리자마자 다시 떨어지면 누전 가능성이 높아요. 여러 번 반복하지 말고, 의심되는 기기 플러그를 뽑은 뒤 연락 주세요.'),('누전 위치를 바로 찾을 수 있나요?','회로를 나눠 측정하면 대부분 원인 회로나 기기를 좁힐 수 있어요. 벽 속 배선 문제는 현장 상황에 따라 시간이 더 걸릴 수 있어요.')]),
 dict(slug='chadangi',svc='차단기 교체',h1='누전차단기 교체·수리, 필요한 것만',
  title='강남 누전차단기 교체·수리 | 차단기 자꾸 내려갈 때 - 강남누전전기',
  desc='누전차단기가 올리면 바로 떨어지거나, 뜨겁고 탄 냄새가 날 때. 차단기 고장인지 누전·과부하인지 먼저 구분하고 필요할 때만 교체합니다. 강남·서초·서대문 24시 AI 상담원 전화 070-5278-0328.',
  lead='차단기가 내려가는 이유는 크게 세 가지예요. 전기가 새는 누전, 한 회로에 전기를 너무 많이 쓰는 과부하, 그리고 오래된 차단기 자체의 고장. 차단기만 바꿔서는 앞의 두 가지가 해결되지 않기 때문에 시공업체의 원인 점검이 먼저예요.',
  sym=[('올리면 바로 떨어져요','레버를 올리자마자 다시 내려가면 누전이나 단락 가능성이 커요.'),('전열기구 켤 때만 떨어져요','온수매트·히터·전기레인지를 한꺼번에 쓰면 과부하로 떨어질 수 있어요.'),('차단기가 뜨겁거나 탄 냄새',"차단기 주변이 뜨겁거나 냄새가 나면 접속부 불량일 수 있어 바로 점검이 필요해요."),('레버가 헐겁거나 안 올라가요','오래된 차단기는 내부 부품이 닳아 제 역할을 못 하기도 해요.')],
  cause=['차단기 노후·내부 고장','배선이나 가전의 누전','한 회로에 몰린 전열기구 과부하','단자 조임 불량으로 인한 발열'],
  steps=['분전반 상태와 차단기 표시를 확인해요','시공업체가 누전·과부하·차단기 고장 중 무엇인지 점검해요','교체가 필요하면 업체가 견적을 안내하고 교체해요','교체 후 시험 버튼과 부하로 동작을 확인해요'],
  imgs=[('02-ceiling-wiring-lighting-before-after.jpg','천장 배선 정리와 조명 마감'),('07-ceiling-light-wiring-after.jpg','천장 마감 후 배선 인출')],
  faq=[('차단기만 바꾸면 해결되나요?','차단기 자체가 고장이면 해결되지만, 누전이나 과부하가 원인이면 새 차단기도 똑같이 내려가요. 그래서 원인 점검이 먼저예요.'),('시험 버튼은 뭔가요?','누전차단기의 시험 버튼을 누르면 정상 제품은 바로 떨어져요. 눌러도 안 떨어지면 차단기 점검이 필요해요. 젖은 손으로는 만지지 마세요.')]),
 dict(slug='jeongjeon',svc='정전 긴급',h1='갑자기 정전됐을 때, 24시간',
  title='강남 정전 긴급 수리 24시 | 집만 정전됐을 때 - 강남누전전기',
  desc='갑자기 집 전체나 일부 방만 정전됐을 때 확인할 것과 24시간 접수. 원인 점검과 복구는 연결된 시공업체가 합니다. 강남·서초·서대문 중심 서울 전 지역 AI 상담원 전화 070-5278-0328.',
  lead='불이 갑자기 꺼졌다면 먼저 우리 집만의 문제인지 확인해 보세요. 이웃집과 복도까지 꺼졌다면 외부 정전일 가능성이 크고, 우리 집만 꺼졌다면 분전반이나 내부 배선 문제일 수 있어요.',
  sym=[('집 전체가 꺼졌어요','메인 차단기가 내려갔거나 다시 올라가지 않는 경우예요.'),('일부 방만 꺼졌어요','해당 방 회로의 차단기, 배선, 콘센트 문제일 수 있어요.'),('차단기는 그대로인데 꺼졌어요','차단기가 올라가 있는데도 전기가 안 들어오면 배선 접속 불량일 수 있어요.'),('밤늦게 정전됐어요','24시간 접수해요. 방문 시간은 시공업체 일정에 따라 달라요.')],
  cause=['메인 누전차단기 동작','특정 회로의 누전·과부하','배선 접속부 불량·단선','외부(한전) 정전'],
  steps=['이웃집도 꺼졌는지 확인해 주세요 (외부 정전이면 한국전력 123)','우리 집만이면 분전반 사진을 홈페이지 폼으로 보내주세요','시공업체가 방문해 계측기로 원인 회로를 찾아요','견적을 듣고 결정하면 업체가 복구해요'],
  imgs=[('05-bathroom-ceiling-wiring.jpg','욕실 천장 배선 작업'),('08-wall-switch-replacement.jpg','벽 스위치 교체 작업')],
  faq=[('아파트 전체가 정전이면요?','이웃집과 공용 복도까지 꺼졌다면 건물이나 외부 전력 문제일 가능성이 커요. 관리사무소나 한국전력(국번 없이 123)에 먼저 확인하세요.'),('냉장고 음식이 걱정돼요','문을 최대한 열지 않으면 한동안 냉기가 유지돼요. 복구되면 차단기를 올리기 전에 큰 전열기구 플러그는 잠시 빼두세요.')]),
 dict(slug='consent',svc='콘센트·스위치',h1='콘센트·스위치 교체, 탄 냄새 나면 바로',
  title='강남 콘센트·스위치 교체 | 탄 냄새·그을림·욕실 방수 콘센트 - 강남누전전기',
  desc='콘센트에서 탄 냄새가 나거나 그을렸을 때, 플러그가 헐겁게 빠질 때, 욕실 방우형 콘센트가 필요할 때. 배선 상태까지 확인하고 안전하게 교체합니다. AI 상담원 전화 070-5278-0328.',
  lead='콘센트·스위치는 작아 보여도 접속이 헐거워지면 열이 나고, 심하면 그을림으로 이어져요. 겉만 바꾸지 않고 뒤쪽 배선과 박스 상태까지 확인한 뒤 마무리합니다.',
  sym=[('탄 냄새가 나요','플러그나 콘센트 주변에서 냄새가 나면 사용을 멈추고 연락 주세요.'),('그을리거나 변색됐어요','검게 변한 자국은 과열 흔적이에요. 박스 안쪽까지 확인이 필요해요.'),('플러그가 헐겁게 빠져요','접촉이 약하면 발열이 생기기 쉬워요.'),('욕실·세탁기 쪽 콘센트','물 튀는 곳에는 덮개가 있는 방우형 콘센트를 권해요.')],
  cause=['오래되어 헐거워진 접촉부','멀티탭·전열기구 과다 사용','물이 튀는 곳의 일반 콘센트','배선 단자 조임 불량'],
  steps=['해당 회로 차단기를 내리고 작업해요','콘센트·스위치 뒤 배선과 박스 상태를 확인해요','시공업체가 용도에 맞는 제품을 안내하고 교체해요','통전 확인 후 깔끔하게 마감해요'],
  imgs=[('01-bathroom-waterproof-outlet-before-after.jpg','욕실 방우형 콘센트 교체 전후'),('04-waterproof-outlet-closeup.jpg','방우형 콘센트 마감'),('09-old-outlet-box-replacement.jpg','그을린 콘센트 박스 교체'),('08-wall-switch-replacement.jpg','벽 스위치 교체')],
  faq=[('콘센트 하나만 바꿔도 접수되나요?','콘센트 하나·스위치 하나도 접수할 수 있어요. 사진을 보내주시면 시공업체에 전달하고, 견적은 업체가 안내해요.'),('욕실에 일반 콘센트를 써도 되나요?','물이 튀는 곳에는 덮개가 있는 방우형 콘센트가 더 안전해요. 맞는 제품은 시공업체가 안내해요.')]),
 dict(slug='jomyung',svc='조명 교체·설치',h1='조명 안 켜지고 깜빡일 때, 교체·설치까지',
  title='강남 조명 교체·설치·수리 | 전등 안 켜짐·깜빡임·천장 배선 - 강남누전전기',
  desc='전등이 안 켜지거나 깜빡일 때, 오래된 등을 LED 등으로 바꾸거나 새로 달 때. 스위치·배선·등기구 중 어디가 문제인지 확인하고 교체·설치합니다. 강남·서초·서대문 24시 AI 상담원 전화 070-5278-0328.',
  lead='불이 안 들어온다고 꼭 등기구가 고장 난 건 아니에요. 스위치, 천장 속 배선 접속, 등기구 안 부품 중 어디가 문제인지 먼저 확인하고, 교체가 필요할 때만 바꿉니다. 새 조명을 달 때는 천장 배선 상태까지 보고 마감해요.',
  sym=[('전등이 아예 안 켜져요','스위치를 눌러도 반응이 없으면 등기구, 스위치, 배선 접속 중 하나가 문제일 수 있어요.'),('깜빡이거나 늦게 켜져요','등기구 안 부품이 오래되었거나 접속이 헐거우면 깜빡임이 생기기도 해요.'),('오래된 등을 바꾸고 싶어요','기존 등을 떼고 새 LED 등으로 교체하면서 배선 상태도 함께 확인해요.'),('새 자리에 조명을 달고 싶어요','천장 마감 상태를 보고 배선을 빼낼 자리를 잡아 설치해요.')],
  cause=['등기구 안 부품의 노후·고장','스위치 접점 불량','천장 속 배선 접속부 헐거움','오래된 등기구 자체의 수명'],
  steps=['증상과 사진으로 등기구·스위치·배선 중 어디인지 좁혀요','해당 회로 차단기를 내리고 작업해요','배선 상태를 확인하고 필요한 부분만 교체·설치해요','점등을 확인하고 천장을 깔끔하게 마감해요'],
  imgs=[('02-ceiling-wiring-lighting-before-after.jpg','천장 노출 배선 정리와 조명 마감 전후'),('06-ceiling-exposed-wiring-before.jpg','천장 노출 배선 정리 전'),('07-ceiling-light-wiring-after.jpg','천장 마감 후 조명 자리 배선 인출')],
  faq=[('제가 산 등기구도 설치할 수 있나요?','접수할 때 등기구 사진을 함께 남겨주세요. 설치 가능 여부는 시공업체가 확인해요.'),('불이 안 켜지면 전구부터 바꿔 봐야 하나요?','전구를 바꿀 수 있는 등이면 먼저 바꿔 보세요. 그래도 안 켜지면 스위치나 배선 문제일 수 있으니 사진과 함께 연락 주세요.')]),
]
NAV=[('nujeon','누전'),('chadangi','차단기'),('jeongjeon','정전'),('consent','콘센트'),('jomyung','조명'),('check','자가진단'),('log','시공 일지')]
CSS=""":root{color-scheme:light;--g:#082A4E;--g2:#051D36;--lime:#FFE3B8;--coral:#F58A07;--bg:#fff;--ink:#111827;--mute:#4B5563;--line:#DCE2EA;--card:#F4F6F9}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Pretendard",-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all;overflow-x:clip}
a{color:inherit}h1,h2,h3{line-height:1.25;margin:0 0 .5em;font-family:"Do Hyeon","Pretendard",sans-serif;font-weight:400}h2{font-size:clamp(24px,3.6vw,34px)}h3{font-size:18px}
.wrap{max-width:1100px;margin:0 auto;padding:0 20px}section{padding:56px 0}
.top{background:var(--g);color:#fff;position:sticky;top:0;z-index:5}.top .wrap{display:flex;align-items:center;gap:16px;height:58px}
.logo{font-weight:700;text-decoration:none;font-size:18px;display:flex;align-items:center;gap:8px}.logo img{width:30px;height:30px}.nav{display:flex;gap:14px;margin-left:auto;font-size:15px}.nav a{text-decoration:none;opacity:.9}.nav a[aria-current]{text-decoration:underline;opacity:1}
.tcall{background:var(--coral);color:#fff;text-decoration:none;font-weight:700;padding:8px 12px;border-radius:8px;white-space:nowrap}
@media(max-width:820px){.nav{display:none}.tcall{margin-left:auto}}
.crumb{font-size:14px;color:var(--lime);margin-bottom:10px}.crumb a{color:var(--lime)}
.hero{background:var(--g);color:#fff;padding:40px 0 52px}.hero h1{font-size:clamp(30px,5vw,46px);line-height:1.1}.hero p{color:var(--lime);max-width:680px;font-size:17px}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}.btn{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 20px;border-radius:10px;font-weight:700;text-decoration:none}
.btn.p{background:var(--coral);color:#fff}.btn.s{border:2px solid rgba(230,245,200,.6);color:#fff}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:14px}.card{background:var(--card);border-radius:14px;padding:20px}.card p{margin:0;color:var(--mute)}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:36px}@media(max-width:820px){.two{grid-template-columns:minmax(0,1fr)}}
ul.dot{margin:0;padding:0;list-style:none}ul.dot li{padding:10px 0;border-bottom:1px solid var(--line)}
ol.st{margin:0;padding:0;list-style:none;counter-reset:s}ol.st li{counter-increment:s;padding:12px 0 12px 48px;position:relative;border-bottom:1px solid var(--line)}ol.st li::before{content:counter(s);position:absolute;left:0;top:10px;width:32px;height:32px;border-radius:50%;background:var(--g);color:#fff;display:grid;place-items:center;font-weight:700}
.ph{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px}.ph figure{margin:0;background:var(--card);border-radius:12px;overflow:hidden}.ph img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}.ph figcaption{padding:10px 12px;font-size:14px}
.faq details{border-bottom:1px solid var(--line)}.faq summary{cursor:pointer;font-weight:700;padding:14px 0}.faq p{margin:0 0 14px;color:var(--mute)}
.band{background:var(--g);color:#fff;text-align:center}.band p{color:var(--lime)}.band .cta{justify-content:center}
.more{display:flex;flex-wrap:wrap;gap:10px}.more a{border:1px solid var(--line);border-radius:999px;padding:8px 16px;text-decoration:none;font-weight:600}
footer{background:#051D36;color:#cfe3dc;font-size:14px;padding:24px 0 90px}
.bar{position:fixed;left:0;right:0;bottom:0;display:none;gap:8px;padding:10px 12px;background:rgba(5,29,54,.96);z-index:6}.bar a{flex:1;min-height:46px}@media(max-width:820px){.bar{display:flex}}
a:focus-visible,summary:focus-visible{outline:3px solid var(--coral);outline-offset:2px}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}"""
def page(p):
    url=BASE+p['slug']+'/'
    ld=[{"@context":"https://schema.org","@type":"Service","name":p['svc'],"serviceType":p['svc'],"areaServed":["서울 강남구","서울 서초구","서울 서대문구","서울특별시"],"provider":{"@type":"Organization","name":"강남누전전기","telephone":"+82-70-5278-0328","url":BASE,"address":{"@type":"PostalAddress","addressLocality":"강남구 삼성동","addressRegion":"서울특별시","addressCountry":"KR"}},"url":url},
        {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in p['faq']]},
        {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"강남누전전기","item":BASE},{"@type":"ListItem","position":2,"name":p['svc'],"item":url}]}]
    nav=''.join(f'<a href="../{s}/"{" aria-current=\"page\"" if s==p["slug"] else ""}>{n}</a>' for s,n in NAV)
    others=''.join(f'<a href="../{s}/">{n} 안내</a>' for s,n in NAV if s not in (p['slug'],'check','log'))
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p['title'])}</title>
<meta name="description" content="{E(p['desc'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="강남누전전기">
<meta property="og:title" content="{E(p['title'])}"><meta property="og:description" content="{E(p['desc'])}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}img/{p['imgs'][0][0]}">
<meta name="theme-color" content="#082A4E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Do+Hyeon&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<link rel="icon" type="image/png" href="../assets/logo.png">
<link rel="stylesheet" href="../symptom.css">
{''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False)+'</script>' for x in ld)}
{ANALYTICS}
</head>
<body><p class="svc-notice" style="margin:0;padding:10px 20px;background:#E6EAEF;color:#17202B;font-size:14px;line-height:1.6;text-align:center;word-break:keep-all">강남누전전기는 전기공사를 하지 않는 연결 서비스입니다. 공사 계약과 시공 책임의 당사자는 연결된 시공업체입니다. <a href="/privacy/" style="color:inherit;text-decoration:underline">개인정보 처리방침</a></p>
<header class="top"><div class="wrap"><a class="logo" href="../"><img src="../assets/logo.png" alt="강남누전전기 로고">강남누전전기</a><nav class="nav" aria-label="증상별 안내">{nav}</nav><a class="tcall" href="tel:{TEL}">☎ {TELD}</a></div></header>
<section class="hero"><div class="wrap">
<div class="crumb"><a href="../">강남누전전기 홈</a> › {E(p['svc'])}</div>
<h1>{E(p['h1'])}</h1><p>{E(p['lead'])}</p>
<div class="cta"><a class="btn p" href="tel:{TEL}">AI 상담원 전화 {TELD}</a><a class="btn s" href="{FORM}">사진 한 장 남기기</a></div>
</div></section>
<section><div class="wrap"><h2>이런 증상이면 {E(p['svc'])} 점검이 필요해요</h2><div class="grid">
{''.join(f'<article class="card"><h3>{E(t)}</h3><p>{E(d)}</p></article>' for t,d in p['sym'])}
</div></div></section>
<section style="background:var(--card)"><div class="wrap two">
<div><h2>흔한 원인</h2><ul class="dot">{''.join(f'<li>{E(c)}</li>' for c in p['cause'])}</ul></div>
<div><h2>이렇게 진행해요</h2><ol class="st">{''.join(f'<li>{E(s)}</li>' for s in p['steps'])}</ol></div>
</div></section>
<section><div class="wrap"><h2>강남누전전기 시공 사진</h2><div class="ph">
{''.join(f'<figure><img src="../img/{f}" alt="강남누전전기 {E(p["svc"])} 관련 시공: {E(c)}" loading="lazy" decoding="async"><figcaption>{E(c)}</figcaption></figure>' for f,c in p['imgs'])}
</div></div></section>
<section style="background:var(--card)"><div class="wrap faq"><h2>자주 묻는 질문</h2>
{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q,a in p['faq'])}
<h3 style="margin-top:32px">다른 증상 안내</h3><div class="more">{others}<a href="../check/">차단기 자가진단</a></div>
</div></section>
<section class="band"><div class="wrap"><h2>사진 한 장으로 시공업체를 연결해 드려요</h2><p>강남·서초·서대문 중심 서울 전 지역 · 24시간 연중무휴</p>
<div class="cta"><a class="btn p" href="tel:{TEL}">AI 상담원 전화 {TELD}</a><a class="btn s" href="{FORM}">사진 한 장 남기기</a></div></div></section>
<footer><div class="wrap"><strong>강남누전전기</strong> · 서울 강남구 삼성동 · 24시간 연중무휴 · AI 상담원 전화 {TELD}</div></footer>
<div class="bar"><a class="btn p" href="tel:{TEL}">☎ AI 상담원 전화</a><a class="btn s" href="{FORM}">사진 남기기</a></div>
</body>
</html>'''
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in PAGES:
    os.makedirs(f'{OUT}/{p["slug"]}',exist_ok=True)
    open(f'{OUT}/{p["slug"]}/index.html','w',encoding='utf-8').write(page(p))
print('ok',[p['slug'] for p in PAGES])
