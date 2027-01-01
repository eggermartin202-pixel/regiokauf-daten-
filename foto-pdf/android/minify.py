"""Verdichtet ../index.html für die App. Verhalten bleibt gleich, die CSP-Prüfsummen werden neu berechnet."""
import base64, hashlib, pathlib, re, subprocess, sys

here = pathlib.Path(__file__).parent
t = (here / "../index.html").read_text("utf-8")
run = lambda cmd, s: subprocess.run([str(here / "node_modules/.bin" / cmd[0]), *cmd[1:]], input=s, capture_output=True, text=True, check=True).stdout.strip()
js = re.search(r"<script>(.*?)</script>", t, re.S).group(1)
css = re.search(r"<style>(.*?)</style>", t, re.S).group(1)
body = t.replace(js, "\0").replace(css, "\1")
body = re.sub(r"\s*\n\s*", "\n", body)
body = re.sub(r">\n<", "><", body).replace("\n", " ").strip()
js = run(["terser", "--ecma", "2022", "--compress", "passes=4,unsafe_math=false", "--mangle", "--format", "ascii_only=false"], js)
css = run(["esbuild", "--loader=css", "--minify", "--target=chrome100", "--charset=utf8"], css)
for tag, s in (("script", js), ("style", css)):
    h = base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
    body, n = re.subn(rf"{tag}-src '[^']*'", lambda _: f"{tag}-src 'sha256-{h}'", body, count=1)
    assert n == 1
pathlib.Path(sys.argv[1]).write_text(body.replace("\0", js).replace("\1", css), "utf-8")
