#!/usr/bin/env python3
"""Cat on the Keyboard - one-frame denial gag. Stdlib only, deterministic.
Renders 1024x1024 PNG to /output/entry.png (2x supersampled)."""
import array, math, os, struct, sys, zlib

W = H = 1024
SS = 2
INK = (38, 28, 40)
ORANGE = (245, 146, 52)
ORANGE_D = (214, 105, 32)
CREAM = (255, 231, 199)
PINK = (255, 140, 160)

FONT = {
'A':["01110","10001","10001","11111","10001","10001","10001"],
'B':["11110","10001","10001","11110","10001","10001","11110"],
'C':["01110","10001","10000","10000","10000","10001","01110"],
'D':["11100","10010","10001","10001","10001","10010","11100"],
'E':["11111","10000","10000","11110","10000","10000","11111"],
'F':["11111","10000","10000","11110","10000","10000","10000"],
'G':["01110","10001","10000","10111","10001","10001","01111"],
'H':["10001","10001","10001","11111","10001","10001","10001"],
'I':["01110","00100","00100","00100","00100","00100","01110"],
'J':["00111","00010","00010","00010","00010","10010","01100"],
'K':["10001","10010","10100","11000","10100","10010","10001"],
'L':["10000","10000","10000","10000","10000","10000","11111"],
'M':["10001","11011","10101","10101","10001","10001","10001"],
'N':["10001","11001","10101","10011","10001","10001","10001"],
'O':["01110","10001","10001","10001","10001","10001","01110"],
'P':["11110","10001","10001","11110","10000","10000","10000"],
'Q':["01110","10001","10001","10001","10101","10010","01101"],
'R':["11110","10001","10001","11110","10100","10010","10001"],
'S':["01111","10000","10000","01110","00001","00001","11110"],
'T':["11111","00100","00100","00100","00100","00100","00100"],
'U':["10001","10001","10001","10001","10001","10001","01110"],
'V':["10001","10001","10001","10001","10001","01010","00100"],
'W':["10001","10001","10001","10101","10101","10101","01010"],
'X':["10001","01010","00100","00100","00100","01010","10001"],
'Y':["10001","01010","00100","00100","00100","00100","00100"],
'Z':["11111","00001","00010","00100","01000","10000","11111"],
'0':["01110","10001","10011","10101","11001","10001","01110"],
'1':["00100","01100","00100","00100","00100","00100","01110"],
'2':["01110","10001","00001","00110","01000","10000","11111"],
'3':["11111","00010","00100","00010","00001","10001","01110"],
'4':["00010","00110","01010","10010","11111","00010","00010"],
'5':["11111","10000","11110","00001","00001","10001","01110"],
'6':["00110","01000","10000","11110","10001","10001","01110"],
'7':["11111","00001","00010","00100","01000","01000","01000"],
'8':["01110","10001","10001","01110","10001","10001","01110"],
'9':["01110","10001","10001","01111","00001","00010","01100"],
';':["00000","00100","00100","00000","00100","00100","01000"],
',':["00000","00000","00000","00000","00100","00100","01000"],
'.':["00000","00000","00000","00000","00000","00110","00110"],
'!':["00100","00100","00100","00100","00100","00000","00100"],
'?':["01110","10001","00001","00110","00100","00000","00100"],
"'":["00100","00100","01000","00000","00000","00000","00000"],
'[':["00111","00100","00100","00100","00100","00100","00111"],
']':["11100","00100","00100","00100","00100","00100","11100"],
'-':["00000","00000","00000","01110","00000","00000","00000"],
' ':["00000"]*7,
}

class Canvas:
    def __init__(self):
        self.w, self.h = W*SS, H*SS
        self.buf = bytearray(self.w*self.h*3)
    def span(self, y, x0, x1, col):
        y = int(y); x0 = max(0, int(x0)); x1 = min(self.w-1, int(x1))
        if y < 0 or y >= self.h or x1 < x0: return
        i = (y*self.w + x0)*3
        self.buf[i:i+(x1-x0+1)*3] = bytes(col)*(x1-x0+1)
    def rect(self, x, y, w, h, col):
        for yy in range(int(y*SS), int((y+h)*SS)):
            self.span(yy, x*SS, (x+w)*SS-1, col)
    def ellipse(self, cx, cy, rx, ry, col):
        for yy in range(int((cy-ry)*SS), int((cy+ry)*SS)+1):
            dy = (yy/SS - cy)/ry
            if abs(dy) >= 1: continue
            dx = rx*math.sqrt(1-dy*dy)
            self.span(yy, (cx-dx)*SS, (cx+dx)*SS, col)
    def blend_ellipse(self, cx, cy, rx, ry, col, a):
        for yy in range(int((cy-ry)*SS), int((cy+ry)*SS)+1):
            if yy < 0 or yy >= self.h: continue
            dy = (yy/SS - cy)/ry
            if abs(dy) >= 1: continue
            dx = rx*math.sqrt(1-dy*dy)
            x0, x1 = max(0,int((cx-dx)*SS)), min(self.w-1,int((cx+dx)*SS))
            base = yy*self.w*3
            for x in range(x0, x1+1):
                i = base + x*3
                self.buf[i]   = int(self.buf[i]*(1-a) + col[0]*a)
                self.buf[i+1] = int(self.buf[i+1]*(1-a) + col[1]*a)
                self.buf[i+2] = int(self.buf[i+2]*(1-a) + col[2]*a)
    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)*SS), int(max(ys)*SS)+1):
            y = yy/SS; xs = []
            for i in range(len(pts)):
                x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                self.span(yy, xs[i]*SS, xs[i+1]*SS, col)
    def line(self, p1, p2, width, col):
        d = math.hypot(p2[0]-p1[0], p2[1]-p1[1])
        steps = max(2, int(d/3))
        for i in range(steps+1):
            t = i/steps
            self.ellipse(p1[0]+(p2[0]-p1[0])*t, p1[1]+(p2[1]-p1[1])*t,
                         width/2, width/2, col)
    def arc(self, cx, cy, rx, ry, a0, a1, width, col):
        steps = max(8, int(abs(a1-a0)*40))
        prev = None
        for i in range(steps+1):
            a = a0 + (a1-a0)*i/steps
            p = (cx+rx*math.cos(a), cy+ry*math.sin(a))
            if prev: self.line(prev, p, width, col)
            prev = p
    def rrect(self, x, y, w, h, r, col):
        self.rect(x+r, y, w-2*r, h, col)
        self.rect(x, y+r, w, h-2*r, col)
        for cx, cy in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]:
            self.ellipse(cx, cy, r, r, col)
    def orrect(self, x, y, w, h, r, col, ow=7):
        self.rrect(x-ow, y-ow, w+2*ow, h+2*ow, r+ow, INK)
        self.rrect(x, y, w, h, r, col)
    def oellipse(self, cx, cy, rx, ry, col, ow=7):
        self.ellipse(cx, cy, rx+ow, ry+ow, INK)
        self.ellipse(cx, cy, rx, ry, col)
    def opoly(self, pts, col, ow=7):
        cx = sum(p[0] for p in pts)/len(pts); cy = sum(p[1] for p in pts)/len(pts)
        big = []
        for x, y in pts:
            d = math.hypot(x-cx, y-cy) or 1
            big.append((x+(x-cx)/d*ow, y+(y-cy)/d*ow))
        self.poly(big, INK); self.poly(pts, col)
    def text(self, x, y, s, scale, col):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for r, row in enumerate(g):
                for c, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx+c*scale, y+r*scale, scale, scale, col)
            cx += 6*scale
        return cx
    def text_w(self, s, scale):
        return len(s)*6*scale - scale
    def rot_rect(self, cx, cy, w, h, ang, col, ow=0):
        def pts(ww, hh):
            out = []
            for dx, dy in [(-ww/2,-hh/2),(ww/2,-hh/2),(ww/2,hh/2),(-ww/2,hh/2)]:
                out.append((cx+dx*math.cos(ang)-dy*math.sin(ang),
                            cy+dx*math.sin(ang)+dy*math.cos(ang)))
            return out
        if ow: self.poly(pts(w+2*ow, h+2*ow), INK)
        self.poly(pts(w, h), col)

def draw():
    c = Canvas()
    # --- room: dark wall, flash spotlight ---
    for i in range(64):
        t = i/63
        col = (int(18+26*t), int(26+34*t), int(52+40*t))
        c.rect(0, i*16, W, 16, col)
    c.ellipse(470, 520, 640, 580, (54, 68, 98))
    c.ellipse(470, 520, 500, 460, (68, 84, 112))
    # desk
    c.rect(0, 800, W, 224, (92, 58, 44))
    c.rect(0, 800, W, 14, (120, 78, 56))

    # --- monitor with glowing gibberish ---
    c.orrect(58, 42, 908, 418, 26, (30, 32, 48), 8)
    c.rrect(88, 72, 848, 358, 16, (178, 238, 255))
    c.ellipse(512, 248, 408, 164, (206, 246, 255))
    # window dots
    for i, col in enumerate([(255,95,86),(255,189,46),(39,201,63)]):
        c.ellipse(122+i*42, 102, 13, 13, col)
    c.rect(268, 92, 300, 20, (120, 190, 215))
    lines = [("ASDFGHJKL;;;;;;", (24, 60, 96)),
             ("ITWASNTMEOW!!!", (214, 40, 60)),
             ("QWERTYUIOP[[[[", (24, 60, 96)),
             ("ZXCVBNM,,,,,,,", (24, 60, 96))]
    for i, (s, col) in enumerate(lines):
        c.text(112, 116+i*56, s, 7, col)
    # SENT stamp, tilted, bottom right of screen (clear of the head)
    c.rot_rect(812, 366, 248, 84, -0.14, (214, 40, 60), 0)
    c.rot_rect(812, 366, 228, 64, -0.14, (255, 246, 230), 0)
    c.text(820-c.text_w("SENT!", 6)//2, 366-21, "SENT!", 6, (214, 40, 60))

    # --- tail curling up on the right ---
    tail = [(640, 790), (800, 760), (880, 660), (862, 540), (920, 452)]
    for i in range(len(tail)-1):
        c.line(tail[i], tail[i+1], 74, INK)
    for i in range(len(tail)-1):
        c.line(tail[i], tail[i+1], 58, ORANGE)
    for p in [(838, 700), (872, 596), (892, 500)]:
        c.ellipse(p[0], p[1], 30, 17, ORANGE_D)
    c.ellipse(910, 472, 27, 15, ORANGE_D)

    # --- keyboard (foreground trapezoid) ---
    c.opoly([(96, 742), (928, 742), (1006, 1024), (18, 1024)], (44, 46, 66), 8)
    rows = [(758, 52, 128, 852, "QWERTYUIOP"),
            (822, 58, 104, 884, "ASDFGHJKL;"),
            (892, 64, 76, 916, "ZXCVBNM,.?")]
    glow = {(1, 9), (2, 8)}
    for ri, (y, kh, x0, x1, letters) in enumerate(rows):
        n = len(letters); kw = (x1-x0)/n
        for i, ch in enumerate(letters):
            kx = x0 + i*kw
            col = (255, 214, 64) if (ri, i) in glow else (232, 236, 245)
            c.orrect(kx+4, y, kw-8, kh, 10, col, 4)
            c.text(kx+kw/2-10, y+kh/2-14, ch, 4, (40, 44, 70))
    # spacebar
    c.orrect(300, 966, 424, 46, 12, (232, 236, 245), 4)

    # --- cat body sitting ON the keyboard ---
    c.oellipse(430, 742, 238, 196, ORANGE, 8)
    c.ellipse(430, 786, 138, 122, CREAM)          # belly
    # haunches / feet on keys
    c.oellipse(232, 884, 96, 58, ORANGE, 7)
    c.oellipse(628, 900, 96, 58, ORANGE, 7)
    for fx in (196, 232, 268):
        c.line((fx, 852), (fx, 892), 7, INK)
    # body stripes
    for sx, sy in [(268, 668), (592, 668), (248, 736), (612, 736)]:
        c.arc(sx, sy, 44, 30, 0.4, 2.4, 13, ORANGE_D)

    # --- raised denying paw (left, palm out: "stop, wasn't me") ---
    c.line((300, 700), (168, 596), 92, INK)
    c.line((300, 700), (168, 596), 74, ORANGE)
    c.oellipse(150, 566, 72, 80, ORANGE, 8)
    c.ellipse(150, 588, 38, 34, PINK)            # main pad
    for tx, ty in [(104, 516), (150, 500), (196, 516)]:
        c.ellipse(tx, ty, 17, 22, PINK)          # toe beans
    # motion ticks by raised paw
    for p1, p2 in [((52, 486), (86, 520)), ((38, 580), (76, 580)), ((56, 668), (90, 636))]:
        c.line(p1, p2, 11, (255, 244, 200))

    # --- planted paw still on the keys (right) ---
    c.line((566, 712), (716, 838), 96, INK)
    c.line((566, 712), (716, 838), 78, ORANGE)
    c.oellipse(742, 862, 88, 62, ORANGE, 8)
    for tx in (688, 730, 772, 810):
        c.line((tx, 824), (tx-6, 872), 8, INK)
        c.ellipse(tx-8, 884, 15, 13, PINK)
    # impact starbursts where paw mashes keys
    for cx, cy in [(648, 800), (838, 806)]:
        for a in range(0, 360, 45):
            r = math.radians(a)
            c.line((cx+math.cos(r)*16, cy+math.sin(r)*16),
                   (cx+math.cos(r)*38, cy+math.sin(r)*38), 9, (255, 214, 64))
    # flying keycaps
    for cx, cy, ang, ch in [(880, 700, 0.5, "K"), (936, 786, -0.4, ";"),
                            (812, 624, 0.9, "9")]:
        c.rot_rect(cx, cy, 64, 64, ang, (255, 255, 255), 5)
        c.text(cx-10, cy-14, ch, 4, (40, 44, 70))

    # --- head (lowered so the gibberish lines stay visible above) ---
    # ears
    c.opoly([(252, 396), (286, 214), (428, 306)], ORANGE, 8)
    c.opoly([(608, 396), (574, 214), (432, 306)], ORANGE, 8)
    c.poly([(294, 362), (308, 264), (388, 318)], PINK)
    c.poly([(566, 362), (552, 264), (472, 318)], PINK)
    c.oellipse(430, 492, 248, 206, ORANGE, 8)
    # forehead stripes
    for sx in (372, 430, 488):
        c.line((sx, 302), (sx, 358), 16, ORANGE_D)
    c.arc(258, 492, 40, 64, -1.1, 1.1, 14, ORANGE_D)
    c.arc(602, 492, 40, 64, math.pi-1.1, math.pi+1.1, 14, ORANGE_D)
    # muzzle
    c.ellipse(430, 604, 128, 82, CREAM)
    # huge innocent eyes, pupils side-eyeing up-right (toward SENT)
    for ex in (336, 524):
        c.oellipse(ex, 486, 64, 78, (255, 255, 255), 7)
        c.ellipse(ex+25, 461, 27, 34, INK)
        c.ellipse(ex+34, 449, 9, 11, (255, 255, 255))
    # pleading brows: bent, inner ends raised high
    c.line((284, 390), (340, 364), 11, INK)
    c.line((340, 364), (394, 354), 11, INK)
    c.line((576, 390), (520, 364), 11, INK)
    c.line((520, 364), (466, 354), 11, INK)
    # nose + tiny denying mouth (small wobble)
    c.opoly([(404, 576), (456, 576), (430, 606)], PINK, 5)
    c.arc(408, 614, 24, 16, 0.15*math.pi, 0.95*math.pi, 9, INK)
    c.arc(452, 614, 24, 16, 0.05*math.pi, 0.85*math.pi, 9, INK)
    # blush + whiskers
    c.ellipse(268, 586, 44, 26, (255, 168, 148))
    c.ellipse(592, 586, 44, 26, (255, 168, 148))
    for sgn in (-1, 1):
        for dy, tilt in [(-16, -26), (4, 0), (24, 26)]:
            c.line((430+sgn*104, 594+dy), (430+sgn*238, 594+dy+tilt), 6, (255, 248, 235))
    # sweat drop of guilt
    c.opoly([(646, 306), (618, 364), (674, 364)], (110, 200, 255), 5)
    c.ellipse(646, 364, 28, 26, (110, 200, 255))
    c.ellipse(636, 356, 8, 12, (255, 255, 255))

    # --- speech bubble: the denial ---
    c.orrect(14, 330, 244, 132, 34, (255, 255, 255), 7)
    c.text(14+(244-c.text_w("ME?", 8))//2, 346, "ME?", 8, INK)
    c.text(14+(244-c.text_w("NEVER.", 6))//2, 414, "NEVER.", 6, (214, 40, 60))
    return c

def write_png(c, path):
    # Fast exact 2x2 box downsample: spread channels into 16-bit fields of
    # 64-bit words (slice assignment, C speed), average 4 words per output
    # pixel (field sums stay < 1020, so no cross-channel carry), repack.
    assert SS == 2 and sys.byteorder == "little"
    wide = bytearray(c.w * c.h * 8)
    wide[0::8] = c.buf[0::3]
    wide[2::8] = c.buf[1::3]
    wide[4::8] = c.buf[2::3]
    px = array.array("Q")
    px.frombytes(bytes(wide))
    avg = array.array("Q", bytes(W * H * 8))
    stride = c.w
    for y in range(H):
        src = (2 * y) * stride
        dst = y * W
        for x in range(W):
            a = src + 2 * x
            avg[dst + x] = (px[a] + px[a+1] + px[a+stride] + px[a+stride+1]) >> 2
    packed = avg.tobytes()
    out = bytearray(W * H * 3)
    out[0::3] = packed[0::8]
    out[1::3] = packed[2::8]
    out[2::3] = packed[4::8]
    raw = b"".join(b"\x00" + bytes(out[i:i+W*3]) for i in range(0, len(out), W*3))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    c = draw()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        size = write_png(c, path)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = "output/entry.png"
        size = write_png(c, path)
    print(f"wrote {path} {W}x{H} {size} bytes")

if __name__ == "__main__":
    main()
