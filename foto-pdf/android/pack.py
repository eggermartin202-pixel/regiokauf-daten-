"""Packt die APK so dicht wie möglich (Zopfli). resources.arsc muss unkomprimiert und auf 4 Byte ausgerichtet sein."""
import sys, zipfile, zlib, struct
import zopfli.zlib

src, dex, dst = sys.argv[1:]
files = [(i.filename, zipfile.ZipFile(src).read(i)) for i in zipfile.ZipFile(src).infolist()] + [("classes.dex", open(dex, "rb").read())]
files.sort(key=lambda f: f[0] != "resources.arsc")
out, toc = b"", b""
for name, data in files:
    n, raw = name.encode(), zopfli.zlib.compress(data, numiterations=200)[2:-4]
    store = name == "resources.arsc" or len(raw) >= len(data)
    body, method = (data, 0) if store else (raw, 8)
    extra = b"\0" * (-(len(out) + 30 + len(n)) % 4) if store else b""
    head = struct.pack("<HHHHHIII", 20, 0, method, 0, 0x21, zlib.crc32(data), len(body), len(data))
    toc += b"PK\1\2" + struct.pack("<H", 20) + head + struct.pack("<HHHHHII", len(n), 0, 0, 0, 0, 0, len(out)) + n
    out += b"PK\3\4" + head + struct.pack("<HH", len(n), len(extra)) + n + extra + body
open(dst, "wb").write(out + toc + b"PK\5\6" + struct.pack("<HHHHIIH", 0, 0, len(files), len(files), len(toc), len(out), 0))
