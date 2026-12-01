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
    def grad(self, top, bot):
        for y in range(self.S):
            t = y/self.S
            c = tuple(int(top[i] + (bot[i]-top[i])*t) for i in range(3))
            for x in range(self.S): self.set(x, y, c)
    def disc(self, cx, cy, r, c):
        for y in range(int(cy-r), int(cy+r)+1):
            for x in range(int(cx-r), int(cx+r)+1):
                if (x-cx)**2 + (y-cy)**2 <= r*r: self.set(x, y, c)
    def ell(self, cx, cy, rx, ry, c):
        for y in range(int(cy-ry), int(cy+ry)+1):
            for x in range(int(cx-rx), int(cx+rx)+1):
                if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1: self.set(x, y, c)
    def rrect(self, x0, y0, x1, y1, r, c):
        for y in range(int(y0), int(y1)+1):
            for x in range(int(x0), int(x1)+1):
                dx = max(x0+r-x, 0, x-(x1-r)); dy = max(y0+r-y, 0, y-(y1-r))
                if dx*dx + dy*dy <= r*r: self.set(x, y, c)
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
        for y in range(int(cy-s*0.25), int(cy+s*0.95)+1):
            t=(y-(cy-s*0.25))/(s*1.2)
            hw=s*0.85*(1-t)
            for x in range(int(cx-hw), int(cx+hw)+1): self.set(x, y, c)
    def down(self, f):
        S = self.S; W = S//f; out = bytearray(W*W*3)
        for y in range(W):
            for x in range(W):
                r = g = b = 0
                for dy in range(f):
                    for dx in range(f):
                        i = ((y*f+dy)*S + x*f+dx)*3
                        r += self.px[i]; g += self.px[i+1]; b += self.px[i+2]
                j = (y*W+x)*3; out[j] = r//(f*f); out[j+1] = g//(f*f); out[j+2] = b//(f*f)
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
