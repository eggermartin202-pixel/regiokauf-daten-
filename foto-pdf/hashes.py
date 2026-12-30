"""Nach jeder Änderung an index.html ausführen: trägt die Prüfsummen von Skript und Stil in die Sperrliste (CSP) ein."""
import base64, hashlib, pathlib, re

p = pathlib.Path(__file__).with_name("index.html")
t = p.read_bytes().decode("utf-8")
for tag in ("script", "style"):
    body = re.search(rf"<{tag}>(.*?)</{tag}>", t, re.S).group(1)
    h = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
    t = re.sub(rf"{tag}-src '[^']*'", lambda _: f"{tag}-src 'sha256-{h}'", t, count=1)
p.write_bytes(t.encode("utf-8"))
