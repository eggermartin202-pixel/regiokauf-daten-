"""Builds compositions/captions.html from assets/words.json (word-by-word captions)."""
import json, html, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
words = json.loads((root / "assets/words.json").read_text())
groups, cur = [], []
for w in words:
    if len(w["text"]) >= 14 and cur:
        groups.append(cur); cur = []
    cur.append(w)
    t = w["text"]
    if t[-1] in ".!?:," or len(cur) == 3 or len(t) >= 14 or (len(cur) == 2 and len(cur[0]["text"]) + len(t) > 16):
        groups.append(cur); cur = []
if cur: groups.append(cur)
spans, js = [], []
for gi, g in enumerate(groups):
    start = max(0.1, g[0]["start"] - 0.04)
    nxt = groups[gi + 1][0]["start"] - 0.04 if gi + 1 < len(groups) else 30
    end = min(nxt, g[-1]["end"] + 0.35, 29.98)
    inner = " ".join(f'<span id="cw{w["id"][1:]}" class="cw">{html.escape(w["text"])}</span>' for w in g)
    spans.append(f'    <div id="cg{gi}" class="cg clip" data-start="{start:.3f}" data-duration="{end - start:.3f}"><div class="cg-in">{inner}</div></div>')
    for wi, w in enumerate(g):
        sid = "#cw" + w["id"][1:]
        js.append(f'      tl.fromTo("{sid}", {{ opacity: 0, scale: 0.55, y: 26 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.11, ease: "back.out(3)" }}, {w["start"]:.3f});')
        js.append(f'      tl.fromTo("{sid}", {{ color: "#ffffff" }}, {{ color: "#ffe14d", duration: 0.04 }}, {w["start"]:.3f});')
        if wi + 1 < len(g):
            js.append(f'      tl.to("{sid}", {{ color: "#ffffff", duration: 0.06 }}, {g[wi + 1]["start"]:.3f});')
    js.append(f'      tl.set("#cg{gi} .cg-in", {{ opacity: 0 }}, {end:.3f});')
doc = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cg {{ position: absolute; left: 0; top: 1030px; width: 1080px; height: 210px; overflow: visible; }}
    .cg-in {{ font-family: "Archivo Black", sans-serif; font-size: 92px; position: absolute; left: 120px; width: 660px; bottom: 0; text-align: center; line-height: 1.05; }}
    .cw {{
      display: inline-block; font-family: "Archivo Black", sans-serif; font-size: 92px; color: #fff;
      -webkit-text-stroke: 14px #111; paint-order: stroke fill; letter-spacing: 0.005em;
      text-shadow: 0 8px 0 #111; margin: 0 0.06em; transform-origin: 50% 80%;
    }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(spans)}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      document.querySelectorAll("#root .cg-in").forEach((el) => {{
        const fit = window.__hyperframes && window.__hyperframes.fitTextFontSize;
        if (!fit) return;
        const r = fit(el.textContent.trim(), {{ fontFamily: "Archivo Black", fontWeight: 400, maxWidth: 640, baseFontSize: 92, minFontSize: 56, step: 2 }});
        if (r && r.fontSize) {{ el.style.fontSize = r.fontSize + "px"; el.querySelectorAll(".cw").forEach((s) => (s.style.fontSize = r.fontSize + "px")); }}
      }});
{chr(10).join(js)}
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
'''
(root / "compositions/captions.html").write_text(doc)
print(len(groups), "groups")
for g in groups: print(f'{g[0]["start"]:5.2f}', " ".join(w["text"] for w in g))
