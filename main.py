import math, struct, zlib

def write_png(path, w, h, px):
    raw = b''.join(b'\x00' + bytes(px[y*w*3:(y+1)*w*3]) for y in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)

class C:
    def __init__(self, S):
        self.S = S; self.px = bytearray(S*S*3)
    def set(self, x, y, c):
        if 0 <= x < self.S and 0 <= y < self.S:
            i = (y*self.S + x)*3; self.px[i:i+3] = bytes(c)
    def _span(self, y, xlo, xhi, cb):
        if 0 <= y < self.S:
            if xlo < 0: xlo = 0
            if xhi >= self.S: xhi = self.S - 1
            if xlo <= xhi:
                i = (y*self.S + xlo)*3
                self.px[i:i+(xhi-xlo+1)*3] = cb*(xhi-xlo+1)
    def grad(self, top, bot):
        S = self.S
        for y in range(S):
            t = y/S
            c = bytes(int(top[i] + (bot[i]-top[i])*t) for i in range(3))
            i = y*S*3
            self.px[i:i+S*3] = c*S
    def disc(self, cx, cy, r, c):
        cb = bytes(c); S = self.S; rr = r*r
        xa = int(cx-r); xb = int(cx+r)
        for y in range(max(0, int(cy-r)), min(S-1, int(cy+r))+1):
            d2 = (y-cy)**2
            if d2 > rr: continue
            half = math.sqrt(rr - d2)
            xlo = math.ceil(cx-half); xhi = math.floor(cx+half)
            while xlo > xa and (xlo-1-cx)**2 + d2 <= rr: xlo -= 1
            while xhi < xb and (xhi+1-cx)**2 + d2 <= rr: xhi += 1
            while xlo <= xhi and (xlo-cx)**2 + d2 > rr: xlo += 1
            while xhi >= xlo and (xhi-cx)**2 + d2 > rr: xhi -= 1
            self._span(y, max(xlo, xa), min(xhi, xb), cb)
    def ell(self, cx, cy, rx, ry, c):
        cb = bytes(c); S = self.S
        xa = int(cx-rx); xb = int(cx+rx)
        for y in range(max(0, int(cy-ry)), min(S-1, int(cy+ry))+1):
            ty = ((y-cy)/ry)**2
            if ty > 1: continue
            half = rx*math.sqrt(1-ty)
            xlo = math.ceil(cx-half); xhi = math.floor(cx+half)
            while xlo > xa and ((xlo-1-cx)/rx)**2 + ty <= 1: xlo -= 1
            while xhi < xb and ((xhi+1-cx)/rx)**2 + ty <= 1: xhi += 1
            while xlo <= xhi and ((xlo-cx)/rx)**2 + ty > 1: xlo += 1
            while xhi >= xlo and ((xhi-cx)/rx)**2 + ty > 1: xhi -= 1
            self._span(y, max(xlo, xa), min(xhi, xb), cb)
    def rrect(self, x0, y0, x1, y1, r, c):
        cb = bytes(c); S = self.S; rr = r*r
        xa = int(x0); xb = int(x1)
        for y in range(max(0, int(y0)), min(S-1, int(y1))+1):
            dy = max(y0+r-y, 0, y-(y1-r))
            rem = rr - dy*dy
            if rem < 0: continue
            h = math.sqrt(rem)
            xlo = math.ceil(x0+r-h); xhi = math.floor(x1-r+h)
            def ok(x):
                dx = max(x0+r-x, 0, x-(x1-r))
                return dx*dx + dy*dy <= rr
            while xlo > xa and ok(xlo-1): xlo -= 1
            while xhi < xb and ok(xhi+1): xhi += 1
            while xlo <= xhi and not ok(xlo): xlo += 1
            while xhi >= xlo and not ok(xhi): xhi -= 1
            self._span(y, max(xlo, xa), min(xhi, xb), cb)
    def line(self, x0, y0, x1, y1, w, c):
        n = max(int(math.hypot(x1-x0, y1-y0)*2), 1)
        for i in range(n+1):
            t = i/n; self.disc(x0+(x1-x0)*t, y0+(y1-y0)*t, w/2, c)
    def arc(self, cx, cy, r, a0, a1, w, c):
        for i in range(61):
            a = a0 + (a1-a0)*i/60
            self.disc(cx + r*math.cos(a), cy + r*math.sin(a), w/2, c)

    def heart(self, cx, cy, s, c):
        self.disc(cx-s*0.42, cy-s*0.25, s*0.46, c)
        self.disc(cx+s*0.42, cy-s*0.25, s*0.46, c)
        cb = bytes(c)
        for y in range(int(cy-s*0.25), int(cy+s*0.95)+1):
            t=(y-(cy-s*0.25))/(s*1.2)
            hw=s*0.85*(1-t)
            self._span(y, int(cx-hw), int(cx+hw), cb)
    def down(self, f):
        S = self.S; W = S//f; out = bytearray(W*W*3); px = self.px
        if f == 2:
            rowlen = S*3
            for y in range(W):
                r0 = px[(2*y)*rowlen:(2*y+1)*rowlen]
                r1 = px[(2*y+1)*rowlen:(2*y+2)*rowlen]
                j = y*W*3
                out[j:j+W*3:3] = bytes((a+b+c+d)//4 for a, b, c, d in zip(r0[0::6], r0[3::6], r1[0::6], r1[3::6]))
                out[j+1:j+W*3:3] = bytes((a+b+c+d)//4 for a, b, c, d in zip(r0[1::6], r0[4::6], r1[1::6], r1[4::6]))
                out[j+2:j+W*3:3] = bytes((a+b+c+d)//4 for a, b, c, d in zip(r0[2::6], r0[5::6], r1[2::6], r1[5::6]))
            return W, out
        ff = f*f
        for y in range(W):
            for x in range(W):
                r = g = b = 0
                base = (y*f*S + x*f)*3
                for dy in range(f):
                    i = base + dy*S*3
                    for dx in range(f):
                        r += px[i]; g += px[i+1]; b += px[i+2]; i += 3
                j = (y*W+x)*3; out[j] = r//ff; out[j+1] = g//ff; out[j+2] = b//ff
        return W, out

S = 2048
cv = C(S)
cv.grad((255, 238, 210), (255, 203, 158))
# warm sun glow behind robot
for r in range(int(S*0.42), 0, -8):
    t = r/(S*0.42)
    c = (int(255), int(240 - 20*t), int(205 - 45*t))
    cv.disc(S*0.5, S*0.46, r, c)
cx = S*0.5; cy = S*0.55
body = (252, 248, 240); shade = (238, 228, 212); dark = (96, 72, 60); accent = (228, 120, 88)
# ground shadow
cv.ell(cx, cy+S*0.345, S*0.30, S*0.042, (232, 182, 140))
# feet
cv.ell(cx-S*0.125, cy+S*0.325, S*0.075, S*0.034, dark)
cv.ell(cx+S*0.125, cy+S*0.325, S*0.075, S*0.034, dark)
# body with side shading
cv.rrect(cx-S*0.235, cy-S*0.04, cx+S*0.235, cy+S*0.315, S*0.10, body)
cv.rrect(cx+S*0.13, cy-S*0.04, cx+S*0.235, cy+S*0.315, S*0.10, shade)
cv.rrect(cx-S*0.235, cy+S*0.225, cx+S*0.235, cy+S*0.315, S*0.05, accent)
# arms (accent sleeves) reaching to mug
cv.line(cx-S*0.22, cy+S*0.07, cx-S*0.115, cy+S*0.155, S*0.062, accent)
cv.line(cx+S*0.22, cy+S*0.07, cx+S*0.115, cy+S*0.155, S*0.062, accent)
# mug
mx, my, ms = cx, cy+S*0.155, S*0.175
cv.arc(mx+ms*0.80, my+ms*0.02, ms*0.30, -1.2, 1.2, ms*0.14, (196, 76, 58))
cv.rrect(mx-ms*0.64, my-ms*0.52, mx+ms*0.64, my+ms*0.56, ms*0.18, (210, 88, 66))
cv.rrect(mx+ms*0.30, my-ms*0.52, mx+ms*0.64, my+ms*0.56, ms*0.18, (196, 76, 58))
cv.ell(mx, my-ms*0.52, ms*0.64, ms*0.165, (112, 68, 40))
cv.ell(mx-ms*0.18, my-ms*0.54, ms*0.24, ms*0.06, (235, 200, 152))
cv.heart(mx, my+ms*0.06, ms*0.22, (255, 242, 224))
# hands over mug sides
cv.disc(mx-ms*0.64, my+ms*0.05, S*0.034, body)
cv.disc(mx+ms*0.64, my+ms*0.05, S*0.034, body)
# head
cv.rrect(cx-S*0.30, cy-S*0.40, cx+S*0.30, cy-S*0.01, S*0.13, body)
cv.rrect(cx+S*0.19, cy-S*0.40, cx+S*0.30, cy-S*0.01, S*0.13, shade)
cv.rrect(cx-S*0.365, cy-S*0.27, cx-S*0.295, cy-S*0.13, S*0.032, accent)
cv.rrect(cx+S*0.295, cy-S*0.27, cx+S*0.365, cy-S*0.13, S*0.032, accent)
# antenna (fully in frame)
cv.line(cx, cy-S*0.40, cx+S*0.015, cy-S*0.475, S*0.022, dark)
cv.disc(cx+S*0.018, cy-S*0.49, S*0.036, accent)
cv.disc(cx+S*0.008, cy-S*0.50, S*0.012, (255, 220, 190))
# face screen
cv.rrect(cx-S*0.24, cy-S*0.345, cx+S*0.24, cy-S*0.07, S*0.09, (58, 48, 58))
ex = S*0.105; ey = cy-S*0.225
cv.arc(cx-ex, ey+S*0.012, S*0.046, math.pi*1.05, math.pi*1.95, S*0.021, (255, 240, 200))
cv.arc(cx+ex, ey+S*0.012, S*0.046, math.pi*1.05, math.pi*1.95, S*0.021, (255, 240, 200))
cv.arc(cx, cy-S*0.155, S*0.042, math.pi*0.15, math.pi*0.85, S*0.017, (255, 240, 200))
cv.ell(cx-S*0.185, cy-S*0.15, S*0.037, S*0.021, (244, 150, 130))
cv.ell(cx+S*0.185, cy-S*0.15, S*0.037, S*0.021, (244, 150, 130))
# steam hearts
for dx, ph, hs in ((-0.30, 0, 0.10), (0.02, 1.5, 0.13), (0.34, 3.0, 0.09)):
    for i in range(30):
        t = i/30
        cv.disc(mx + dx*ms + math.sin(t*5+ph)*ms*0.07, my - ms*0.66 - t*ms*0.55, ms*0.042, (255, 252, 244))
    cv.heart(mx + dx*ms, my - ms*1.30, ms*hs, (244, 150, 130))
W, out = cv.down(2)
def write_entry():
    import os
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, exist_ok=True)
    write_png(os.path.join(outdir, 'entry.png'), W, W, out)

write_entry()
