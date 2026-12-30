#!/usr/bin/env python3
"""Link-preview image for the Keeper site.

  python3 _og/build.py          draw media/og-home.jpg and update the image tags in every page
  python3 _og/build.py --check  fail if the image or the tags are older than what the home page says

The headline, lead, availability and price come from index.html; the screen is media/ipad-map.jpg.
?v= is a hash of all of that, so apps that keep old previews fetch the new picture.
"""
import hashlib, html, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://fbmore.github.io/keeper-app/"
OUT = ROOT / "media/og-home.jpg"
PAGES = ["index.html", "support.html", "privacy.html", "terms.html"]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TAGS = re.compile(r'<meta property="og:image" .*?(?=<link rel="stylesheet")', re.S)

# Comments are dropped first: index.html keeps the future App Store button in one.
home = re.sub(r"<!--.*?-->", "", (ROOT / "index.html").read_text(), flags=re.S)


def find(what, pattern):
    match = re.search(pattern, home, re.S)
    if not match:
        sys.exit(f"index.html has no {what}: update the pattern in _og/build.py")
    return match[1].strip()


def plain(text):
    return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", text)))


words = {
    "headline": find("headline", r"<h1>(.*?)</h1>"),
    "lead": find("lead", r'<p class="lead">(.*?)</p>'),
    "cta": find("App Store button", r'class="cta"[^>]*>(.*?)</'),
    "price": find("price", r'class="price"[^>]*>\s*<h2>(.*?)</h2>'),
}
page = (ROOT / "_og/home.html").read_text()
for key, value in words.items():
    page = page.replace("{{%s}}" % key, value)

version = hashlib.sha256(
    page.encode() + (ROOT / "media/ipad-map.jpg").read_bytes() + (ROOT / "media/icon.png").read_bytes()
).hexdigest()[:10]
alt = html.escape(f"Keeper: {plain(words['headline'])} The map of a home on iPad, with rooms, shelves and pictures of the items on them.")
tags = f"""<meta property="og:image" content="{SITE}media/og-home.jpg?v={version}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
"""

if "--check" in sys.argv:
    stale = [p for p in PAGES if TAGS.findall((ROOT / p).read_text()) != [tags]]
    if stale or not OUT.exists():
        sys.exit(f"Share image is out of date ({', '.join(stale) or 'no image'}): run python3 _og/build.py")
    print("Share image is up to date")
    sys.exit()

with tempfile.NamedTemporaryFile("w", suffix=".html", dir=ROOT / "_og") as f, tempfile.TemporaryDirectory() as tmp:
    f.write(page)
    f.flush()
    shot = pathlib.Path(tmp) / "og.png"
    subprocess.run([CHROME, "--headless", "--hide-scrollbars", "--allow-file-access-from-files",
                    f"--user-data-dir={tmp}/profile", "--window-size=1200,630", "--virtual-time-budget=2000",
                    f"--screenshot={shot}", f"file://{f.name}"], check=True, capture_output=True, timeout=60)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "88", str(shot), "--out", str(OUT)],
                   check=True, capture_output=True)

for p in PAGES:
    text, count = TAGS.subn(lambda _: tags, (ROOT / p).read_text())
    if count != 1:
        sys.exit(f"{p}: expected one og:image block before the stylesheet, found {count}")
    (ROOT / p).write_text(text)
print(f"{OUT.relative_to(ROOT)}  {OUT.stat().st_size // 1024} KB  v={version}")
