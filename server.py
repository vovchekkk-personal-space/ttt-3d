import functools
import http.server
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.abspath(__file__))


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


def make_icon_png(path: str) -> None:
    w, h = 128, 128
    rows = []
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            r, g, b, a = 11, 18, 34, 255
            if 10 <= x <= 117 and 10 <= y <= 117:
                if x in (10, 11, 116, 117) or y in (10, 11, 116, 117):
                    r, g, b = 56, 189, 248
            lx = x - 42
            ly = y - 44
            if abs(lx) <= 18 and abs(ly) <= 18 and (abs(lx - ly) <= 4 or abs(lx + ly) <= 4):
                r, g, b = 52, 211, 153
            ox = x - 84
            oy = y - 82
            d2 = ox * ox + oy * oy
            if 11 * 11 <= d2 <= 20 * 20:
                r, g, b = 251, 113, 133
            row.extend((r, g, b, a))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main() -> None:
    make_icon_png(os.path.join(ROOT, "icon.png"))
    handler = functools.partial(NoCacheHandler, directory=ROOT)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8790), handler)
    print("TTT 3D server listening on http://0.0.0.0:8790/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
