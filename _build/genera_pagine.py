# Genera le pagine separate dei viaggi (/capodanno/, /neve/, /sharm/) partendo da index.html,
# e aggiorna sitemap.xml. Da rilanciare ogni volta che si modifica index.html:
#   python3 _build/genera_pagine.py
import json, os, re, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://ricatravel.it'
TRIPS = {
  'capodanno': dict(
    title='Capodanno tra sconosciuti ai Piani Resinelli | Ricatravel',
    desc='Capodanno con 100 sconosciuti ai Piani Resinelli, dal 30 dicembre al 2 gennaio: casa alpina, pensione completa, ciaspolate e festa. 467 €.',
    name='Capodanno tra sconosciuti ai Piani Resinelli', img='capodanno.jpg', price='467', avail='LimitedAvailability'),
  'tenerife': dict(
    title='Tenerife tra sconosciuti: viaggio di gruppo alle Canarie | Ricatravel',
    desc='Tenerife in gruppo dal 17 al 22 gennaio 2027: Teide al tramonto, Masca, Anaga, spiagge e lezione di surf, con appartamenti e auto inclusi. 497 €.',
    name='Tenerife tra sconosciuti', img='tenerife.jpg', price='497', avail='LimitedAvailability'),
  'neve': dict(
    title='Weekend sulla neve in Val di Sole tra sconosciuti | Ricatravel',
    desc='Weekend sulla neve in Val di Sole dal 22 al 25 gennaio 2027: sci a Marilleva e Folgarida, apreski e agriturismo in stile chalet. 657 €.',
    name='Weekend sulla neve in Val di Sole', img='neve.jpg', price='657', avail='InStock'),
  'sharm': dict(
    title='Sharm el-Sheikh in gruppo tra sconosciuti | Ricatravel',
    desc='Viaggio di gruppo a Sharm el-Sheikh: 6 giorni di mare e deserto, snorkeling tra i coralli del Mar Rosso e nuovi amici. Date in arrivo, 687 €.',
    name='Sharm el-Sheikh in gruppo', img='sharm-new.jpg', price='687', avail=None),
}

def sub1(s, pattern, repl):
    s2, n = re.subn(pattern, lambda m: repl, s, count=1)
    assert n == 1, pattern
    return s2

src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
for key, t in TRIPS.items():
    url = f'{SITE}/{key}/'
    s = src
    s = sub1(s, r'<title>.*?</title>', f'<title>{t["title"]}</title>')
    s = sub1(s, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{t["desc"]}">')
    s = sub1(s, r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">')
    s = sub1(s, r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">')
    s = sub1(s, r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t["title"].split(" | ")[0]}">')
    s = sub1(s, r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{t["desc"]}">')
    offer = {'@type': 'Offer', 'price': t['price'], 'priceCurrency': 'EUR', 'url': url}
    if t['avail']: offer['availability'] = 'https://schema.org/' + t['avail']
    ld = {'@context': 'https://schema.org', '@type': 'TouristTrip', 'name': t['name'], 'description': t['desc'],
          'url': url, 'image': f'{SITE}/{t["img"]}', 'offers': offer,
          'provider': {'@type': 'TravelAgency', 'name': 'Ricatravel', 'url': SITE + '/'}}
    s = sub1(s, r'<script type="application/ld\+json">.*?</script>',
             '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
             f'<script>window.START_PAGE = "{key}";</script>')
    # la foto principale di questo viaggio si carica subito
    sec = re.search(r'<section id="%s".*?</section>' % key, s, re.S).group(0)
    hero = re.search(r'<div class="tp-hero">\s*<img[^>]*>', sec).group(0)
    s = s.replace(hero, hero.replace(' loading="lazy"', ' fetchpriority="high"'))
    # il video della home non serve all'apertura di questa pagina
    s = s.replace('preload="auto"', 'preload="none"')
    os.makedirs(os.path.join(ROOT, key), exist_ok=True)
    open(os.path.join(ROOT, key, 'index.html'), 'w', encoding='utf-8').write(s)

today = datetime.date.today().isoformat()
urls = [SITE + '/'] + [f'{SITE}/{k}/' for k in TRIPS]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sm += ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n'
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
print('ok:', ', '.join(urls))
