"""Render static pages. Run from the repository root with python3 build.py."""
import json
import re
from pathlib import Path
from html import escape as esc

studio = 'Hamdan Studios'
support = 'https://github.com/mohammadhamdan1991/mohammadhamdan1991.github.io/issues'
games = {}
for file in sorted(Path('games').glob('*/game.json')):
    slug = file.parent.name
    assert re.fullmatch('[a-z0-9-]+', slug)
    game = json.loads(file.read_text())
    assert game['icon'].startswith('/') and Path(game['icon'][1:]).is_file()
    assert game['privacy'] and game['support']
    games[slug] = game


def link(url, label, style=''):
    assert url.startswith(('https://', '/', 'mailto:'))
    return f'<a class="{style}" href="{esc(url)}">{esc(label)}</a>'


for lang in ('en', 'ar'):
    ar = lang == 'ar'
    direction = 'rtl' if ar else 'ltr'
    other = 'en' if ar else 'ar'
    index = 'index-ar.html' if ar else 'index.html'
    alternate = 'index.html' if ar else 'index-ar.html'

    def t(en, arabic):
        return arabic if ar else en

    def url(folder):
        return folder + (index if ar else '')

    def render(folder, title, content, footer, legacy=None):
        switch = link(folder + alternate, t('العربية', 'English'), 'btn')
        html = f'''<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · {studio}</title>
<link rel="alternate" hreflang="{other}" href="{folder}{alternate}">
<link rel="icon" href="/mascot.png">
<link rel="stylesheet" href="/site.css?v=flutter">
</head>
<body>
<nav><a class="brand" href="{url('/')}" dir="ltr"><b>H</b> {studio}</a>{switch}</nav>
<main>{content}</main>
<footer><span dir="ltr">© 2026 {studio}</span>{footer}</footer>
</body></html>
'''
        dest = Path(folder.strip('/')) / index
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text(html)
        if legacy:
            Path(legacy + ('-ar' if ar else '') + '.html').write_text(html)

    def sections(items):
        return ''.join(f'<h2>{esc(t(h, ha))}</h2><p>{esc(t(p, pa))}</p>' for h, ha, p, pa in items)

    cards = []
    for slug, game in games.items():
        base = '/' + slug + '/'
        name = game['name']
        title = f'<bdi dir="ltr">{esc(name)}</bdi>'
        help_title = t('Support', 'الدعم')
        policy = t('Privacy policy', 'سياسة الخصوصية')
        links = link(url(base+'support/'), help_title) + link(url(base+'privacy/'), policy)
        back = link(url(base), name)
        logo = f'<img width="320" height="320" src="{esc(game["icon"])}" alt="">'
        if slug == '1pic1word':
            title = '<img class="logo" src="/wordmark.png" alt="1Pic1word" width="384" height="118">'
            board = t('mystery', 'mystery-ar')
            logo = f'<div class="showcase" aria-hidden="true"><i>ϟ</i><i>★</i><img src="/{board}.png" width="280" height="250" alt=""></div>'
        tag = f'<span class="tag">{esc(t(*game["tag"]))}</span>'
        desc = esc(t(*game['description']))
        headline = esc(t(*game['headline']))
        stores = ''.join(link(u, label, 'btn') for label,u in game['stores'].items())
        available = stores or f'<strong>{esc(t(*game["availability"]))}</strong>'
        if not game.get('hidden'):  # Not on the home page yet
            cards.append(f'''<section class="hero"><div><h2>{title}</h2>{tag}{logo}<p>{headline}</p>
{link(url(base), t("Explore the game", "اكتشف اللعبة"), "btn")}</div></section>''')
        render(base, name, f'''<section class="hero"><div><h1>{title}</h1>{tag}{logo}
<h2>{headline}</h2><p>{desc}</p>{available}<div class="links">{links}</div></div></section>''', link(url('/'),t('All games','كل الألعاب')))
        contact = link(support, t('Public support on GitHub', 'الدعم العام على GitHub'), 'btn')
        note = t('Include your game, device model and level. Posts are public. Do not include personal information.', 'اذكر اللعبة وطراز جهازك ورقم المستوى. البلاغات علنية، فلا تذكر أي معلومات شخصية.')
        render(base+'support/', name+' · '+help_title, f'''<article>{back}<h1>{help_title}</h1>
{sections(game['support'])}<h2>{t("Report a problem","الإبلاغ عن مشكلة")}</h2><p>{note}</p>{contact}</article>''',
               back + links, 'support' if slug == '1pic1word' else None)
        providers = ' · '.join(link(u, n) for n,u in game['links'].items())
        render(base+'privacy/', name+' · '+policy, f'''<article>{back}<h1>{policy}</h1>
<p>{studio} · {game["date"]}</p>{sections(game['privacy'])}
<p>{providers}</p>{contact}</article>''', back + links, 'privacy-policy' if slug == '1pic1word' else None)
    intro = t('Puzzle games', 'ألعاب الألغاز')
    render('/', intro, f'<h1 class="sr">{intro}</h1>' + ''.join(cards),
           link(support, t('Studio support', 'دعم الاستوديو')))
