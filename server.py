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


def make_icon_png(path: str, size: int) -> None:
    w, h = size, size
    scale = size / 128.0
    rows = []
    for y in range(h):
        row = bytearray([0])
        sy = y / scale
        for x in range(w):
            sx = x / scale
            r, g, b, a = 11, 18, 34, 255
            if 10 <= sx <= 118 and 10 <= sy <= 118:
                if sx < 12 or sx > 116 or sy < 12 or sy > 116:
                    r, g, b = 56, 189, 248
            lx = sx - 42
            ly = sy - 44
            if abs(lx) <= 18 and abs(ly) <= 18 and (abs(lx - ly) <= 4 or abs(lx + ly) <= 4):
                r, g, b = 52, 211, 153
            ox = sx - 84
            oy = sy - 82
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


def ensure_icons() -> None:
    make_icon_png(os.path.join(ROOT, "icon.png"), 128)
    make_icon_png(os.path.join(ROOT, "icon-192.png"), 192)
    make_icon_png(os.path.join(ROOT, "icon-512.png"), 512)


def main() -> None:
    ensure_icons()
    handler = functools.partial(NoCacheHandler, directory=ROOT)
    server = http.server.ThreadingHTTPServer(("0.0.0.0", 8790), handler)
    print("TTT 3D server listening on http://0.0.0.0:8790/", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
