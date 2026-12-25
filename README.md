# Hamdan Studios

GitHub Pages serves the committed HTML on main. Run `python3 build.py` from this directory to rebuild English and Arabic pages.

## Add a game

1. Copy games/1pic1word/game.json to games/<slug>/game.json and replace all game-specific content, including the privacy disclosures, provider links and date. Use a lowercase URL slug. Supply a public square icon at games/<slug>/icon.png and set icon to /games/<slug>/icon.png.
2. Each pair is English then Arabic. FAQ and privacy entries contain both headings then both paragraphs. Enter published HTTPS links in stores keyed by store name, or leave it empty to show availability. Set "hidden": true to keep a game off the home page.
3. Run `python3 build.py`, then `python3 -m http.server 8000`. Check both languages and the per-game support and privacy links. Commit the data, artwork and generated pages together. Push to main to publish.
4. Use /<slug>/ as the developer website for each listing. Use /<slug>/privacy/ and /<slug>/support/ for its policy and support. Keep app-ads.txt at the site root. Review any new ad partner requirements.

Only publish public content here. Keep app source and signing material private.
