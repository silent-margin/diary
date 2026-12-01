"""posts/*.txt を読んで public/index.html を1枚生成する。外部ライブラリ不要。"""
import html, pathlib, re
from datetime import datetime

# ▼ ブラウザのタブに表示されるタイトル（検索結果にも使われます）
SITE_TITLE = "Silent Margin"

# ▼ ここにあなたの寄付ページ（Buy Me a Coffee や OFUSE）のURLを入れてください
DONATE_URL = "https://buymeacoffee.com/silentmargin"

URL = re.compile(r"(https?://[^\s<]+)")

# コーヒーカップと地球儀のピクトグラム（文字なしSVG）
ICON_COFFEE = """<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/><line x1="6" y1="2" x2="6" y2="4"/><line x1="10" y1="2" x2="10" y2="4"/><line x1="14" y1="2" x2="14" y2="4"/></svg>"""

ICON_GLOBE = """<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>"""

TEMPLATE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="google-site-verification" content="W9a60Lb764XK0tID-36r2-Ril68bZ_4tyglL4i8gqqU" />
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Thoughts and daily logs.">
<title>__TITLE__</title>
<style>
  :root { color-scheme: light dark; --bg:#fff; --fg:#222; --sub:#888; --line:#eaeaea; --link:#0b57d0; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#141414; --fg:#ddd; --sub:#666; --line:#262626; --link:#8ab4f8; }
  }
  body { margin:0; background:var(--bg); color:var(--fg);
         font:16px/1.95 system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;
         top: 0 !important; }
  main { max-width:38rem; margin:0 auto; padding:2.5rem 1.25rem 5rem; }
  header { display:flex; justify-content:flex-end; align-items:center; margin-bottom:2rem; position:relative; }
  .icon-btn { color:var(--sub); background:none; border:none; cursor:pointer; padding:6px;
              display:inline-flex; align-items:center; justify-content:center;
              transition:color .2s, transform .2s; text-decoration:none; }
  .icon-btn:hover { color:var(--fg); transform:translateY(-1px); }
  article { padding:2rem 0; border-top:1px solid var(--line); }
  article:first-of-type { border-top:none; }
  time { display:block; font-size:.78rem; color:var(--sub); margin-bottom:.75rem; letter-spacing:.03em; }
  time a { color:inherit; text-decoration:none; }
  p { margin:0 0 1.1em; overflow-wrap:anywhere; }
  a { color:var(--link); }
  .article-foot { display:flex; justify-content:flex-end; margin-top:1.25rem; }
  footer { margin-top:3rem; padding-top:2rem; border-top:1px solid var(--line); display:flex; justify-content:center; }
  /* Google翻訳バーの見た目を最小限に抑える */
  #google_translate_element { display:none; position:absolute; right:0; top:34px; z-index:10; }
  #google_translate_element.open { display:block; }
  .goog-te-banner-frame, .skiptranslate > iframe { display:none !important; }
  .goog-te-gadget { font-size:0 !important; }
  .goog-te-gadget select { background:var(--bg); color:var(--fg); border:1px solid var(--line);
                           border-radius:6px; padding:4px 8px; font-size:13px; outline:none; }
</style>
</head>
<body>
<main>
<header>
  <button class="icon-btn" onclick="toggleLang()" aria-label="Translate">__GLOBE__</button>
  <div id="google_translate_element"></div>
</header>
__POSTS__
<footer>
  <a class="icon-btn" href="__DONATE_URL__" target="_blank" rel="noopener noreferrer" aria-label="Support">__COFFEE__</a>
</footer>
</main>
<script>
function toggleLang() {
  document.getElementById('google_translate_element').classList.toggle('open');
}
function googleTranslateElementInit() {
  new google.translate.TranslateElement({pageLanguage: 'ja', autoDisplay: false}, 'google_translate_element');
}
</script>
<script src="https://google.com"></script>
</body>
</html>
"""

def label(stem: str) -> str:
    for fmt in ("%Y-%m-%d_%H%M", "%Y-%m-%d"):
        try:
            d = datetime.strptime(stem, fmt)
            return d.strftime("%Y-%m-%d %H:%M") if "%H" in fmt else d.strftime("%Y-%m-%d")
        except ValueError:
            pass
    return stem

def render(text: str) -> str:
    out = []
    for para in re.split(r"\n\s*\n", text.strip()):
        if not para.strip():
            continue
        s = html.escape(para, quote=False)
        s = URL.sub(r'<a href="\1">\1</a>', s)
        out.append("<p>" + s.replace("\n", "<br>") + "</p>")
    return "\n".join(out)

def main():
    files = sorted(pathlib.Path("posts").glob("*.txt"), reverse=True)
    items = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        items.append(
            f'<article id="{f.stem}">\n'
            f'<time><a href="#{f.stem}">{label(f.stem)}</a></time>\n'
            f"{render(text)}\n"
            f'<div class="article-foot">'
            f'<a class="icon-btn" href="{html.escape(DONATE_URL)}" target="_blank" rel="noopener noreferrer" aria-label="Support">{ICON_COFFEE}</a>'
            f'</div>\n'
            f"</article>"
        )
    page = (TEMPLATE
            .replace("__TITLE__", html.escape(SITE_TITLE))
            .replace("__POSTS__", "\n".join(items))
            .replace("__DONATE_URL__", html.escape(DONATE_URL))
            .replace("__GLOBE__", ICON_GLOBE)
            .replace("__COFFEE__", ICON_COFFEE))
    out = pathlib.Path("public")
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"built {len(files)} posts")

if __name__ == "__main__":
    main()
