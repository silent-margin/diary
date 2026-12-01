"""posts/*.txt を読んで public/index.html を1枚生成する。外部ライブラリ不要。"""
import html, pathlib, re
from datetime import datetime

SITE_TITLE = "メモ"

URL = re.compile(r"(https?://[^\s<]+)")

TEMPLATE = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  :root { color-scheme: light dark; --bg:#fff; --fg:#222; --sub:#888; --line:#e5e5e5; --link:#0b57d0; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#161616; --fg:#ddd; --sub:#777; --line:#2a2a2a; --link:#8ab4f8; }
  }
  body { margin:0; background:var(--bg); color:var(--fg);
         font:16px/1.9 system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif; }
  main { max-width:40rem; margin:0 auto; padding:2rem 1.25rem 4rem; }
  h1 { font-size:1.1rem; margin:0 0 2rem; }
  article { padding:1.5rem 0; border-top:1px solid var(--line); }
  time { display:block; font-size:.8rem; color:var(--sub); margin-bottom:.5rem; }
  time a { color:inherit; text-decoration:none; }
  p { margin:0 0 1em; overflow-wrap:anywhere; }
  a { color:var(--link); }
</style>
</head>
<body>
<main>
<h1>__TITLE__</h1>
__POSTS__
</main>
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
    files = sorted(pathlib.Path("posts").glob("*.txt"), reverse=True)  # 新しい順
    items = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        items.append(
            f'<article id="{f.stem}">\n'
            f'<time><a href="#{f.stem}">{label(f.stem)}</a></time>\n'
            f"{render(text)}\n</article>"
        )
    page = TEMPLATE.replace("__TITLE__", html.escape(SITE_TITLE)).replace("__POSTS__", "\n".join(items))
    out = pathlib.Path("public")
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"built {len(files)} posts")

if __name__ == "__main__":
    main()
