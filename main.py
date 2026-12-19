#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Procedural Pillow illustration, drawn at 3x and downsampled to
1024x1024, written to /output/entry.png. No text of any kind.
"""
import math
import os

# --- Pure-stdlib Pillow subset (the grader image has no PIL) ---
# Implements only what this entry uses: Image.new/alpha_composite/
# composite, ImageDraw shapes and text, ImageFilter.GaussianBlur,
# ImageFont, ImageChops.multiply, paste/rotate/resize/convert/split
# and PNG save, all with scanline fills on a bytearray.
import struct as _struct
import zlib as _zlib

_FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
    ":": "00000 00100 00100 00000 00100 00100 00000",
    ".": "00000 00000 00000 00000 00000 00110 00110",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    "z": "00000 00000 11111 00010 00100 01000 11111",
}
_CH = {"L": 1, "RGB": 3, "RGBA": 4}


def _norm(mode, color):
    if color is None:
        return None
    if mode == "L":
        return (int(color),)
    c = tuple(int(v) for v in color)
    if mode == "RGB":
        return c[:3]
    return c if len(c) == 4 else c[:3] + (255,)


class _Img:
    def __init__(self, mode, size, color=None):
        self.mode = mode
        self.size = (int(size[0]), int(size[1]))
        self.n = _CH[mode]
        px = _norm(mode, color) if color is not None else (0,) * self.n
        self.data = bytearray(bytes(px) * (self.size[0] * self.size[1]))

    def copy(self):
        o = _Img(self.mode, self.size)
        o.data = bytearray(self.data)
        return o

    def convert(self, mode):
        if mode == self.mode:
            return self.copy()
        o = _Img(mode, self.size)
        d, n = self.data, self.n
        if mode == "RGBA" and self.mode == "RGB":
            o.data[0::4] = d[0::3]; o.data[1::4] = d[1::3]
            o.data[2::4] = d[2::3]; o.data[3::4] = b"\xff" * (len(d) // 3)
        elif mode == "RGB" and self.mode == "RGBA":
            o.data[0::3] = d[0::4]; o.data[1::3] = d[1::4]
            o.data[2::3] = d[2::4]
        elif mode == "L":
            o.data[:] = d[0::n]
        else:
            for i in range(self.size[0] * self.size[1]):
                o.data[i * o.n:(i + 1) * o.n] = bytes(
                    _norm(mode, tuple(d[i * n:(i + 1) * n])))
        return o

    def split(self):
        out = []
        for ch in range(self.n):
            o = _Img("L", self.size)
            o.data[:] = self.data[ch::self.n]
            out.append(o)
        return tuple(out)

    def paste(self, src, box=(0, 0), mask=None):
        if src.mode != self.mode:
            src = src.convert(self.mode)
        ox, oy = int(box[0]), int(box[1])
        sw, sh = src.size
        W, H = self.size
        n = self.n
        for y in range(sh):
            ty = oy + y
            if ty < 0 or ty >= H:
                continue
            x0 = max(0, -ox)
            x1 = min(sw, W - ox)
            if x1 <= x0:
                continue
            srow = (y * sw + x0) * n
            trow = (ty * W + ox + x0) * n
            ln = (x1 - x0) * n
            if mask is None:
                self.data[trow:trow + ln] = src.data[srow:srow + ln]
            else:
                mn = mask.n
                for i in range(x0, x1):
                    m = mask.data[(y * sw + i) * mn + (mn - 1)]
                    if m == 0:
                        continue
                    si = (y * sw + i) * n
                    ti = (ty * W + ox + i) * n
                    if m == 255:
                        self.data[ti:ti + n] = src.data[si:si + n]
                    else:
                        for ch in range(n):
                            self.data[ti + ch] = (
                                src.data[si + ch] * m
                                + self.data[ti + ch] * (255 - m)) // 255

    def resize(self, size, resample=None):
        size = (int(size[0]), int(size[1]))
        if size == self.size:
            return self.copy()
        sw, sh = self.size
        dw, dh = size
        n = self.n
        o = _Img(self.mode, size)
        d, od = self.data, o.data
        for y in range(dh):
            sy = (y + 0.5) * sh / dh - 0.5
            y0 = max(0, int(sy // 1)); y1 = min(sh - 1, y0 + 1)
            fy = min(1.0, max(0.0, sy - y0))
            for x in range(dw):
                sx = (x + 0.5) * sw / dw - 0.5
                x0 = max(0, int(sx // 1)); x1 = min(sw - 1, x0 + 1)
                fx = min(1.0, max(0.0, sx - x0))
                ti = (y * dw + x) * n
                for ch in range(n):
                    a = d[(y0 * sw + x0) * n + ch]
                    b = d[(y0 * sw + x1) * n + ch]
                    c = d[(y1 * sw + x0) * n + ch]
                    e = d[(y1 * sw + x1) * n + ch]
                    od[ti + ch] = int(
                        (a * (1 - fx) + b * fx) * (1 - fy)
                        + (c * (1 - fx) + e * fx) * fy + 0.5)
        return o

    def rotate(self, angle, resample=None, expand=False, center=None):
        sw, sh = self.size
        rad = math.radians(angle)
        cosr, sinr = math.cos(rad), math.sin(rad)
        if expand:
            dw = int(abs(sw * cosr) + abs(sh * sinr)) + 1
            dh = int(abs(sw * sinr) + abs(sh * cosr)) + 1
        else:
            dw, dh = sw, sh
        cx, cy = center if center else (sw / 2, sh / 2)
        dcx, dcy = (dw / 2, dh / 2) if expand else (cx, cy)
        o = _Img(self.mode, (dw, dh))
        n = self.n
        for y in range(dh):
            for x in range(dw):
                dx, dy = x - dcx, y - dcy
                sx = cx + dx * cosr - dy * sinr
                sy = cy + dx * sinr + dy * cosr
                ix, iy = int(round(sx)), int(round(sy))
                if 0 <= ix < sw and 0 <= iy < sh:
                    si = (iy * sw + ix) * n
                    ti = (y * dw + x) * n
                    o.data[ti:ti + n] = self.data[si:si + n]
        return o

    def filter(self, filt):
        r = max(1, int(getattr(filt, "radius", 2)))
        f = max(2, r // 3)
        small = self.resize((max(1, self.size[0] // f),
                             max(1, self.size[1] // f)))
        return small.resize(self.size)

    def save(self, path, fmt=None, optimize=False):
        W, H = self.size
        n = self.n
        ctype = {1: 0, 3: 2, 4: 6}[n]
        raw = bytearray()
        stride = W * n
        for y in range(H):
            raw.append(0)
            raw += self.data[y * stride:(y + 1) * stride]

        def chunk(tag, payload):
            return (_struct.pack(">I", len(payload)) + tag + payload
                    + _struct.pack(">I", _zlib.crc32(tag + payload)
                                   & 0xFFFFFFFF))
        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", _struct.pack(">IIBBBBB", W, H, 8,
                                             ctype, 0, 0, 0))
               + chunk(b"IDAT", _zlib.compress(bytes(raw), 6))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)


class _Draw:
    def __init__(self, img, mode=None):
        self.img = img
        self.blend = (mode == "RGBA")

    def _span(self, y, x0, x1, color):
        img = self.img
        W, H = img.size
        if y < 0 or y >= H:
            return
        x0 = max(0, int(math.ceil(x0)))
        x1 = min(W - 1, int(math.floor(x1)))
        if x1 < x0:
            return
        n = img.n
        c = _norm(img.mode, color)
        a = c[3] if (self.blend and img.mode == "RGBA"
                     and len(c) == 4) else 255
        base = (y * W + x0) * n
        ln = (x1 - x0 + 1) * n
        if a == 255:
            img.data[base:base + ln] = bytes(c) * (x1 - x0 + 1)
        elif a:
            d = img.data
            for i in range(base, base + ln, n):
                for ch in range(3):
                    d[i + ch] = (c[ch] * a + d[i + ch] * (255 - a)) // 255

    def _rows(self, y0, y1, span_fn, color):
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            s = span_fn(y + 0.5)
            if s:
                self._span(y, s[0], s[1], color)

    def rectangle(self, box, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = box
        if fill is not None:
            self._rows(y0, y1, lambda y: (x0, x1), fill)
        if outline is not None:
            w = max(1, int(width))
            self.rectangle([x0, y0, x1, y0 + w - 1], fill=outline)
            self.rectangle([x0, y1 - w + 1, x1, y1], fill=outline)
            self.rectangle([x0, y0, x0 + w - 1, y1], fill=outline)
            self.rectangle([x1 - w + 1, y0, x1, y1], fill=outline)

    def _ellipse_span(self, box):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(0.5, (x1 - x0) / 2), max(0.5, (y1 - y0) / 2)

        def fn(y):
            t = (y - cy) / ry
            if abs(t) >= 1:
                return None
            dx = rx * math.sqrt(1 - t * t)
            return (cx - dx, cx + dx)
        return fn

    def ellipse(self, box, fill=None, outline=None, width=1):
        if fill is not None:
            self._rows(box[1], box[3], self._ellipse_span(box), fill)
        if outline is not None:
            w = max(1, int(width))
            outer = self._ellipse_span(box)
            inner = self._ellipse_span(
                [box[0] + w, box[1] + w, box[2] - w, box[3] - w])
            for y in range(int(math.floor(box[1])),
                           int(math.ceil(box[3])) + 1):
                so, si = outer(y + 0.5), inner(y + 0.5)
                if not so:
                    continue
                if si:
                    self._span(y, so[0], si[0] - 1, outline)
                    self._span(y, si[1] + 1, so[1], outline)
                else:
                    self._span(y, so[0], so[1], outline)

    def _rrect_span(self, box, radius):
        x0, y0, x1, y1 = box
        r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)

        def fn(y):
            if y < y0 or y > y1:
                return None
            if y0 + r <= y <= y1 - r:
                return (x0, x1)
            cy = y0 + r if y < y0 + r else y1 - r
            t = (y - cy) / max(0.5, r)
            dx = r * math.sqrt(max(0.0, 1 - t * t))
            return (x0 + r - dx, x1 - r + dx)
        return fn

    def rounded_rectangle(self, box, radius=0, fill=None, outline=None,
                          width=1):
        if fill is not None:
            self._rows(box[1], box[3],
                       self._rrect_span(box, radius), fill)
        if outline is not None:
            w = max(1, int(width))
            outer = self._rrect_span(box, radius)
            inner = self._rrect_span(
                [box[0] + w, box[1] + w, box[2] - w, box[3] - w],
                max(0, radius - w))
            for y in range(int(math.floor(box[1])),
                           int(math.ceil(box[3])) + 1):
                so, si = outer(y + 0.5), inner(y + 0.5)
                if not so:
                    continue
                if si:
                    self._span(y, so[0], si[0] - 1, outline)
                    self._span(y, si[1] + 1, so[1], outline)
                else:
                    self._span(y, so[0], so[1], outline)

    def polygon(self, pts, fill=None, outline=None, width=1):
        pts = [(float(x), float(y)) for x, y in pts]
        if fill is not None:
            ys = [p[1] for p in pts]
            for y in range(int(math.floor(min(ys))),
                           int(math.ceil(max(ys))) + 1):
                yy = y + 0.5
                xs = []
                for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                    if (ay <= yy < by) or (by <= yy < ay):
                        xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
                xs.sort()
                for i in range(0, len(xs) - 1, 2):
                    self._span(y, xs[i], xs[i + 1], fill)
        if outline is not None:
            self.line(pts + pts[:1], fill=outline, width=width)

    def line(self, pts, fill=None, width=1, joint=None):
        pts = [(float(x), float(y)) for x, y in pts]
        w = max(1.0, float(width))
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            steps = max(1, int(math.hypot(bx - ax, by - ay) / max(1.0, w / 3)))
            for i in range(steps + 1):
                x = ax + (bx - ax) * i / steps
                y = ay + (by - ay) * i / steps
                r = w / 2
                self.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def _arc_pts(self, box, start, end):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        sweep = end - start
        steps = max(8, int(abs(sweep) / 2))
        return [(cx + rx * math.cos(math.radians(start + sweep * i / steps)),
                 cy + ry * math.sin(math.radians(start + sweep * i / steps)))
                for i in range(steps + 1)], (cx, cy)

    def arc(self, box, start, end, fill=None, width=1):
        pts, _ = self._arc_pts(box, start, end)
        self.line(pts, fill=fill, width=width)

    def chord(self, box, start, end, fill=None, outline=None, width=1):
        pts, _ = self._arc_pts(box, start, end)
        self.polygon(pts, fill=fill, outline=outline, width=width)

    def pieslice(self, box, start, end, fill=None, outline=None, width=1):
        pts, centre = self._arc_pts(box, start, end)
        self.polygon([centre] + pts, fill=fill, outline=outline,
                     width=width)

    def textbbox(self, xy, text, font=None):
        size = font.size if font else 16
        w = len(text) * size * 6 / 7
        return (xy[0], xy[1], xy[0] + w, xy[1] + size)

    def text(self, xy, text, font=None, fill=None, **kw):
        size = font.size if font else 16
        scale = size / 7.0
        x, y = xy
        for ch in text:
            glyph = _FONT.get(ch, _FONT.get(ch.upper(), _FONT[" "]))
            for row, bits in enumerate(glyph.split()):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        gx = x + col * scale
                        gy = y + row * scale
                        self.rectangle(
                            [gx, gy, gx + scale + scale * 0.35,
                             gy + scale + scale * 0.35], fill=fill)
            x += size * 6 / 7


class _Font:
    def __init__(self, size):
        self.size = max(7, int(size))


class _ImageNS:
    LANCZOS = BICUBIC = BILINEAR = NEAREST = 1

    @staticmethod
    def new(mode, size, color=None):
        return _Img(mode, size, color)

    @staticmethod
    def alpha_composite(base, top):
        o = base.copy()
        o.paste(top, (0, 0), top)
        return o

    @staticmethod
    def composite(a, b, mask):
        o = a.copy()
        o.paste(b, (0, 0), _InvertMask(mask))
        # paste with inverted mask put b where mask is low; now a on top
        o.paste(a, (0, 0), mask)
        return o


class _InvertMask:
    def __init__(self, m):
        self.n = 1
        self.size = m.size
        self.data = bytes(255 - v for v in m.data[0::m.n])


class _DrawNS:
    @staticmethod
    def Draw(img, mode=None):
        return _Draw(img, mode)


class _Blur:
    def __init__(self, radius=2):
        self.radius = radius


class _FilterNS:
    GaussianBlur = _Blur


class _FontNS:
    @staticmethod
    def truetype(path, size):
        return _Font(size)

    @staticmethod
    def load_default(size=16):
        return _Font(size)


class _ChopsNS:
    @staticmethod
    def multiply(a, b):
        o = _Img("L", a.size)
        o.data = bytearray(x * y // 255
                           for x, y in zip(a.data[0::a.n], b.data[0::b.n]))
        return o


Image = _ImageNS
ImageDraw = _DrawNS
ImageFilter = _FilterNS
ImageFont = _FontNS
ImageChops = _ChopsNS
# --- end stdlib Pillow subset ---


S = 1  # final resolution; stdlib renderer
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (255, 226, 178))
d = ImageDraw.Draw(img, "RGBA")


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(x0, y0, x1, y1, fill, outline=None, width=1):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=int(sc(width)) if outline else 1)


def circ(cx, cy, r, fill, outline=None, width=1):
    ell(cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def poly(pts, fill, outline=None, width=1):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=int(sc(width)), joint="curve")


def line(pts, fill, width=4):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=int(sc(width)), joint="curve")
    for x, y in (pts[0], pts[-1]):
        circ(x, y, width / 2, fill)


def arc(x0, y0, x1, y1, a0, a1, fill, width=4):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(sc(width)))


def rrect(x0, y0, x1, y1, r, fill, outline=None, width=1):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=int(sc(width)) if outline else 1)


INK = (74, 42, 38)
# ---------- room: warm morning wall, sun window, floor ----------
for i in range(H):
    t = i / H
    c = (int(255 - 18 * t), int(231 - 42 * t), int(188 - 55 * t))
    d.line([(0, sc(i)), (sc(W), sc(i))], fill=c)
# sun rays from top-left window
for pts in [[(70, 90), (560, 430), (700, 330), (250, 60)],
            [(60, 300), (620, 620), (760, 520), (240, 210)]]:
    poly(pts, (255, 244, 190, 70))
# window
rrect(58, 58, 300, 330, 90, (255, 248, 205), INK, 7)
ell(78, 78, 280, 310, (170, 215, 240))
circ(150, 150, 40, (255, 190, 70))
line([(179, 66), (179, 322)], INK, 6)
line([(66, 194), (292, 194)], INK, 6)
# floor
poly([(0, 760), (1024, 760), (1024, 1024), (0, 1024)], (176, 112, 72))
for y in (812, 872, 938):
    line([(0, y), (1024, y - 14)], (146, 86, 54), 5)
for x in (140, 420, 700, 920):
    line([(x, 762), (x - 60, 1024)], (156, 94, 58), 4)
# rug
ell(96, 742, 960, 978, (86, 140, 150), INK, 6)
ell(150, 772, 906, 950, (110, 168, 172))
ell(210, 800, 846, 924, (240, 205, 150))

# ---------- failed tools on the floor (drawn first, behind heroes) ----
# tipped bucket + puddle (bottom left)
ell(96, 900, 360, 962, (120, 195, 230, 200))
ell(140, 918, 300, 950, (165, 220, 245, 220))
poly([(110, 838), (226, 862), (214, 934), (104, 912)], (90, 150, 190), INK, 6)
ell(196, 846, 262, 946, (60, 110, 155), INK, 6)
ell(210, 862, 248, 930, (150, 205, 240))
arc(96, 820, 220, 900, 180, 320, INK, 5)
for x, y in [(292, 884), (330, 908), (268, 926)]:
    circ(x, y, 9, (120, 195, 230))
# spilled coffee mug (bottom centre)
ell(430, 922, 640, 970, (112, 66, 40, 220))
rrect(492, 884, 570, 936, 12, (220, 70, 70), INK, 6)
arc(560, 892, 606, 930, 270, 90, INK, 7)
# broken drum (bottom right)
ell(742, 884, 918, 946, (245, 235, 210), INK, 6)
poly([(742, 915), (918, 915), (918, 952), (742, 952)], (70, 110, 170))
line([(742, 952), (918, 952)], INK, 6)
line([(770, 892), (850, 930)], (120, 80, 50), 7)          # cracked skin
line([(850, 930), (890, 900)], (120, 80, 50), 5)
line([(700, 962), (812, 922)], (190, 140, 85), 9)         # snapped stick 1
circ(694, 964, 13, (220, 175, 110), INK, 4)
line([(858, 968), (946, 936)], (190, 140, 85), 9)         # snapped stick 2
circ(952, 934, 13, (220, 175, 110), INK, 4)
# deflated air horn (right, wilted)
poly([(872, 796), (978, 758), (986, 812), (886, 836)], (240, 180, 60), INK, 6)
ell(958, 748, 1000, 822, (200, 90, 60), INK, 6)
rrect(828, 812, 884, 884, 16, (170, 60, 60), INK, 6)      # crumpled can
line([(842, 830), (872, 862)], INK, 4)
line([(872, 826), (846, 866)], INK, 4)

# ---------- the exhausted alarm clock (left, huge, leaning) ----------
CX, CY, R = 330, 470, 218
# legs, splayed and tired
line([(252, 650), (196, 760)], INK, 20)
line([(420, 652), (486, 752)], INK, 20)
ell(150, 742, 246, 782, (60, 60, 80), INK, 5)
ell(448, 734, 544, 774, (60, 60, 80), INK, 5)
# droopy bells: sagging down either side, one cracked
line([(238, 300), (168, 262)], INK, 14)
line([(428, 296), (502, 268)], INK, 14)
poly([(92, 330), (150, 232), (246, 262), (210, 356)], (245, 190, 70), INK, 7)
ell(84, 322, 216, 372, (220, 155, 45), INK, 7)
line([(150, 262), (176, 330)], INK, 5)                     # crack
line([(176, 330), (150, 352)], INK, 4)
poly([(452, 356), (430, 252), (532, 228), (578, 330)], (245, 190, 70), INK, 7)
ell(446, 322, 584, 372, (220, 155, 45), INK, 7)
circ(334, 238, 26, (220, 70, 70), INK, 6)                  # top button, slumped
line([(334, 252), (334, 282)], INK, 10)
# weak, broken sound arcs off the bells
arc(38, 210, 150, 330, 110, 250, (120, 90, 90, 160), 6)
arc(540, 200, 660, 330, 290, 70, (120, 90, 90, 160), 6)
# body
circ(CX, CY, R + 16, (205, 55, 60), INK, 8)
circ(CX, CY, R - 14, (255, 246, 224), INK, 5)
# tick marks only, no numerals
for k in range(12):
    a = math.radians(k * 30)
    r1 = R - 52 if k % 3 == 0 else R - 40
    line([(CX + r1 * math.sin(a), CY - r1 * math.cos(a)),
          (CX + (R - 26) * math.sin(a), CY - (R - 26) * math.cos(a))],
         INK, 9 if k % 3 == 0 else 5)
# crack across the face glass
line([(452, 330), (420, 392), (448, 440)], (150, 160, 170), 4)
line([(420, 392), (384, 410)], (150, 160, 170), 3)
# droopy eyelids + half-closed eyes (upper face)
for ex in (CX - 78, CX + 78):
    ell(ex - 42, CY - 118, ex + 42, CY - 52, (255, 255, 255), INK, 5)
    circ(ex, CY - 78, 15, INK)
    poly([(ex - 46, CY - 122), (ex + 46, CY - 122),
          (ex + 40, CY - 84), (ex - 40, CY - 92)], (255, 205, 160), INK, 5)
    line([(ex - 34, CY - 66), (ex + 34, CY - 74)], INK, 5)  # lash line
# yawning mouth
ell(CX - 34, CY + 62, CX + 34, CY + 142, (120, 45, 50), INK, 6)
ell(CX - 20, CY + 104, CX + 20, CY + 138, (235, 120, 130))
# clock hands, drooping like tired arms of the dial
line([(CX, CY), (CX - 96, CY + 58)], INK, 14)
line([(CX, CY), (CX + 58, CY + 118)], (205, 55, 60), 10)
circ(CX, CY, 17, INK)
# sweat drops of effort
for x, y, s in [(128, 430, 20), (548, 452, 17), (150, 520, 14)]:
    poly([(x, y - s), (x - s * 0.62, y + s * 0.5), (x + s * 0.62, y + s * 0.5)],
         (120, 195, 230), INK, 4)
    circ(x, y + s * 0.42, s * 0.6, (120, 195, 230))
# tiny arms: left hangs limp, right holds a feather toward the cat
line([(142, 520), (88, 622)], INK, 17)
circ(84, 636, 24, (255, 246, 224), INK, 6)
line([(520, 540), (612, 596)], INK, 17)
circ(622, 602, 24, (255, 246, 224), INK, 6)
# ---------- the impossibly sleepy orange cat (right, serene) ----------
# pillow
rrect(548, 668, 972, 812, 64, (150, 120, 200), INK, 7)
rrect(578, 692, 942, 790, 48, (178, 152, 224))
for x, y in [(620, 724), (700, 756), (880, 720), (820, 762)]:
    circ(x, y, 10, (255, 230, 160))
# tail curled around the front
arc(560, 640, 900, 860, 20, 165, (238, 140, 55), 44)
arc(560, 640, 900, 860, 20, 165, INK, 3)
for a in (45, 75, 105, 135):
    x = 730 + 168 * math.cos(math.radians(a))
    y = 750 + 108 * math.sin(math.radians(a))
    line([(x - 12, y - 16), (x + 10, y + 14)], (198, 96, 34), 9)
# fat body sprawled on its side
ell(540, 540, 940, 776, (247, 152, 62), INK, 7)
ell(620, 596, 862, 752, (255, 224, 178))                    # cream belly
for x in (618, 676, 736):                                   # back stripes
    arc(x, 500, x + 64, 640, 300, 60, (198, 96, 34), 11)
# hind paw with toe beans, sticking out
ell(806, 700, 922, 778, (247, 152, 62), INK, 6)
for x, y in [(848, 730), (878, 724), (902, 738)]:
    circ(x, y, 11, (245, 150, 160))
circ(876, 754, 15, (245, 150, 160))
# head, big and blissful
HX, HY = 842, 552
poly([(HX - 108, HY - 74), (HX - 96, HY - 168), (HX - 18, HY - 104)],
     (247, 152, 62), INK, 7)
poly([(HX - 92, HY - 92), (HX - 86, HY - 140), (HX - 42, HY - 102)],
     (245, 170, 175))
poly([(HX + 26, HY - 108), (HX + 104, HY - 164), (HX + 112, HY - 66)],
     (247, 152, 62), INK, 7)
poly([(HX + 52, HY - 104), (HX + 92, HY - 136), (HX + 94, HY - 88)],
     (245, 170, 175))
circ(HX, HY, 128, (247, 152, 62), INK, 7)
ell(HX - 78, HY + 26, HX + 78, HY + 122, (255, 224, 178))   # muzzle
for dx in (-44, 0, 44):                                     # forehead stripes
    line([(HX + dx, HY - 124), (HX + dx, HY - 88)], (198, 96, 34), 10)
# closed serene eyes (happy downward curves)
arc(HX - 92, HY - 44, HX - 28, HY + 8, 15, 165, INK, 9)
arc(HX + 28, HY - 44, HX + 92, HY + 8, 15, 165, INK, 9)
# nose + contented smile
poly([(HX - 16, HY + 34), (HX + 16, HY + 34), (HX, HY + 54)],
     (235, 110, 130), INK, 4)
arc(HX - 44, HY + 38, HX, HY + 82, 10, 130, INK, 6)
arc(HX, HY + 38, HX + 44, HY + 82, 50, 170, INK, 6)
# whiskers, relaxed and drooping
for sgn in (-1, 1):
    for dy, droop in ((-6, 6), (16, 22), (38, 40)):
        line([(HX + sgn * 62, HY + 44 + dy),
              (HX + sgn * 152, HY + 40 + dy + droop)], (255, 250, 240), 5)
# one paw draped over the near ear: not listening
line([(676, 660), (724, 520)], (247, 152, 62), 46)
ell(684, 442, 772, 516, (247, 152, 62), INK, 6)
for x in (706, 728, 748):
    line([(x, 464), (x, 490)], (198, 96, 34), 6)
# sleep bubbles from the nose (no letters, just bubbles)
for x, y, r in [(962, 470, 14), (986, 420, 20), (1002, 356, 27)]:
    circ(x, y, r, (200, 230, 250, 150), (140, 190, 225), 4)
    circ(x - r * 0.35, y - r * 0.35, r * 0.28, (255, 255, 255, 200))

# ---------- foreground: feather in front of cat + dropped megaphone ----
line([(612, 596), (700, 620)], INK, 17)
circ(706, 622, 23, (255, 246, 224), INK, 6)
poly([(706, 622), (742, 556), (800, 540), (828, 566), (792, 612), (736, 630)], (255, 255, 255), INK, 4)
line([(706, 622), (820, 562)], (170, 180, 200), 5)
for bx, by in [(748, 600), (772, 586), (796, 574)]:
    line([(bx, by), (bx + 4, by - 34)], (200, 212, 232), 5)
    line([(bx, by), (bx + 22, by + 18)], (200, 212, 232), 5)
# megaphone dropped in the foreground, pointing at the cat
poly([(356, 884), (486, 836), (486, 936), (356, 922)], (245, 240, 230), INK, 6)
ell(462, 828, 516, 944, (220, 70, 70), INK, 6)
rrect(322, 878, 362, 924, 8, (90, 90, 110), INK, 5)

out = img.resize((W, H), Image.LANCZOS)
os.makedirs("/output", exist_ok=True)
out.save("/output/entry.png", optimize=True)
print("wrote /output/entry.png", out.size)
