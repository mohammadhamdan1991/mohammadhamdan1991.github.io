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


def render_policies(slug, game):
    pages = game['privacy']
    folder = f'/{slug}/privacy/'
    target = Path(folder.strip('/'))
    target.mkdir(exist_ok=True, parents=True)
    files = {lang: 'index.html' if lang == 'en' else f"index-{lang.split('-')[0]}.html"
             for lang in pages}
    assert len(set(files.values())) == len(files)
    urls = {lang: folder + ('' if lang == 'en' else file) for lang, file in files.items()}
    alternates = '\n'.join(f'<link rel="alternate" hreflang="{lang}" href="{url}">'
                           for lang, url in urls.items())
    providers = ' · '.join(link(url, label) for label, url in game['links'].items())
    for lang, page in pages.items():
        ar = lang == 'ar'
        direction = 'rtl' if ar else 'ltr'
        base = f'/{slug}/' + ('index-ar.html' if ar else '')
        languages = []
        for code, item in pages.items():
            label = esc(item['language'])
            attrs = f'lang="{code}" dir="auto"'
            if code == lang:
                languages.append(f'<strong {attrs} aria-current="page">{label}</strong>')
            else:
                languages.append(f'<a {attrs} href="{urls[code]}" hreflang="{code}">{label}</a>')
        choices = '\n'.join(languages)
        sections = '\n'.join(f'<h2>{esc(h)}</h2>\n<p>{esc(p)}</p>' for h, p in page['sections'])
        title = esc(page['title'])
        name = esc(game['name'])
        html = f'''<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} · {title} · {studio}</title>
{alternates}
<link rel="icon" href="{esc(game['icon'])}">
<link rel="stylesheet" href="/site.css?v=flutter">
<style>
article{{min-width:0}}
article p{{font:400 1rem/1.7 system-ui,sans-serif}}
article h1{{font-size:clamp(1.6rem,5vw,2.25rem)}}
article h2{{font-size:1.25rem}}
.languages{{display:flex;flex-wrap:wrap;gap:.5rem 1rem;margin:1.25rem 0;padding-block:1rem;border-block:1px solid #dfd1bb;font:1rem/1.6 system-ui,sans-serif}}
.languages a,.languages strong{{padding-block:.25rem}}
.languages strong{{color:#624197}}
</style>
</head>
<body>
<nav><a class="brand" href="{"/index-ar.html" if ar else "/"}" dir="ltr"><b>H</b> {studio}</a><a class="btn" href="{base}" dir="ltr">{name}</a></nav>
<main><article>
<h1>{title}</h1>
<p><bdi>{studio}</bdi> · <time datetime="{game['date']}">{esc(page['updated'])}</time></p>
<div class="languages" dir="ltr">
{choices}
</div>
{sections}
<p dir="ltr">{providers}</p>
{link(support, page['contact'], 'btn')}
</article></main>
<footer><span dir="ltr">© 2026 {studio}</span>{link(base, game['name'])}</footer>
</body></html>
'''
        (target / files[lang]).write_text(html)
        if slug == '1pic1word' and lang in ('en', 'ar'):
            legacy = 'privacy-policy-ar.html' if ar else 'privacy-policy.html'
            Path(legacy).write_text(html)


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
        if isinstance(game['privacy'], dict):
            if lang == 'en':
                render_policies(slug, game)
            continue
        providers = ' · '.join(link(u, n) for n,u in game['links'].items())
        render(base+'privacy/', name+' · '+policy, f'''<article>{back}<h1>{policy}</h1>
<p>{studio} · {game["date"]}</p>{sections(game['privacy'])}
<p>{providers}</p>{contact}</article>''', back + links, 'privacy-policy' if slug == '1pic1word' else None)
    intro = t('Puzzle games', 'ألعاب الألغاز')
    render('/', intro, f'<h1 class="sr">{intro}</h1>' + ''.join(cards),
           link(support, t('Studio support', 'دعم الاستوديو')))
