"""Build the standalone candidate from the exact proposed MyST block and production video CSS."""
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CAND = ROOT / "Design/candidates/franck-hertz-video-v1.3.07.06"
def preview():
    source = (CAND / "watch.md").read_text()
    title, iframe, prompt, credit = re.fullmatch(r"````\{admonition\} (.+)\n:class: tip\n\n(<iframe.+</iframe>)\n\n(.+)\n\n(.+)\n````\n", source).groups()
    credit = re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)", r'<a href="\2">\1</a>', escape(credit))
    css = (ROOT / "_static/custom.css").read_text()
    video_css = css[css.index("/* Target YouTube iframes"):css.index("/* -----------------------------\n   Checkpoint margin boxes")]
    # Standalone theme approximation; geometry rules are the exact book rules.
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} — candidate</title>
<style>
:root {{color-scheme: light dark; --paper:#fff; --ink:#24292f; --accent:#16764a; --tint:#e4f3e9; --link:#005fa8;}}
@media(prefers-color-scheme:dark) {{:root {{--paper:#171a20; --ink:#e8e9ec; --accent:#8dd2ac; --tint:#233d30; --link:#92c9ff;}}}}
* {{box-sizing:border-box}}
body {{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 system-ui,sans-serif}}
main {{max-width:950px;padding:24px clamp(12px,3vw,32px);margin:auto}}
.admonition {{margin:1rem 0;border:1px solid var(--accent);border-left:4px solid var(--accent);border-radius:5px;overflow:hidden;padding:0 16px 12px}}
.admonition-title {{margin:0 -16px 16px;padding:10px 16px;background:var(--tint);font-weight:600}}
iframe {{background:#111}}
a {{color:var(--link);text-decoration:underline;overflow-wrap:anywhere}}
a:focus-visible,iframe:focus-visible {{outline:3px solid var(--link);outline-offset:3px}}
{video_css}
</style></head>
<body><main class="bd-content">
<div class="admonition tip">
<p class="admonition-title">{escape(title)}</p>
{iframe}
<p>{escape(prompt)}</p>
<p>{credit}</p>
</div>
<p><small>Standalone author-review candidate. The video is streamed from YouTube; the surrounding theme is a preview of the native book admonition. Open over HTTPS for embedded playback; a local file or restricted browser may show a player error. Use the direct link if needed.</small></p>
</main></body></html>
"""
if __name__ == "__main__":
    (CAND / "Franck-Hertz-video-v1.3.07.06.html").write_text(preview())
