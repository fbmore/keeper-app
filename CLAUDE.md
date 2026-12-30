# Keeper website

Static site on GitHub Pages: pushing `main` publishes it to https://fbmore.github.io/keeper-app/

## Link preview image

Every page shares `media/og-home.jpg`, drawn by `_og/build.py`. It is part of every publish:

1. Run `python3 _og/build.py --check` before each push. If it fails, run `python3 _og/build.py`, look at the picture (nothing cut off, readable when small) and commit it with the change.
2. The words come from `index.html`; never type them into the picture. The image tags in the pages are written by the script too.
3. When the app looks different, replace `media/ipad-map.jpg` with a new screenshot, then run the script. The check can't notice an old screenshot, so compare it with the app.
4. After the push, open the live page's `og:image` address and check that it is the new picture.

A new page needs its own title and description, and goes in `PAGES` in the script. A new kind of page (pricing, a topic) gets its own picture; support and legal pages share this one.
