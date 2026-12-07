"""RAF Day Fighter Scheme (1941-45) livery atlas for the Spitfire Mk IX model.
Quadrants: top u[0,.5] v[.5,1]; bottom u[.5,1] v[.5,1]; right side u[0,.5] v[0,.5]; left side u[.5,1] v[0,.5] (as seen).
Fictional codes and serial; no national insignia."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
N = 2048; Q = 1024; m = 0.004
XMIN, XMAX, YMIN, YMAX, ZMIN, ZMAX = -4.40, 5.35, -5.75, 5.75, -1.15, 1.65
XR, YR, ZR = XMAX - XMIN, YMAX - YMIN, ZMAX - ZMIN
S0 = 9.47 * 0.55
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
DG = hexc('4b5238'); OG = hexc('6a6f71'); MSG = hexc('989d9b'); SKY = hexc('b7c3a0'); YEL = hexc('e3b324')
FUS = [(0.72,.30,.34,.31),(0.90,.36,.42,.35),(1.30,.42,.52,.385),(1.80,.45,.585,.40),(2.40,.48,.645,.415),(3.00,.50,.72,.425),
       (3.70,.51,.80,.43),(4.40,.50,.83,.43),(4.90,.56,.82,.43),(5.25,.80,.78,.41),(5.80,.745,.68,.38),(6.60,.625,.54,.32),
       (7.40,.515,.40,.245),(8.10,.42,.27,.17),(8.65,.34,.15,.105),(9.10,.26,.04,.05)]
fs = np.array([r[0] for r in FUS]); ftop = np.array([r[1] for r in FUS]); fbot = np.array([r[2] for r in FUS]); fhw = np.array([r[3] for r in FUS])
def hw(s): return np.interp(s, fs, fhw, left=0.0, right=0.0)
def top(s): return np.interp(s, fs, ftop)
SEMI = 5.615; CR = 2.547; SQ = 2.60 + 0.25 * CR
def wch(y): return CR * np.sqrt(np.clip(1 - (y / SEMI) ** 2, 0, 1))
def sle(y): return SQ - 0.25 * wch(y)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
px = (np.arange(Q) + 0.5) / Q; tq = (px - m) / (1 - 2 * m)

# camouflage field over (s, w): w is the unwrapped lateral coordinate (top view y, continued down the fuselage sides)
def camo(s, w):
    f = (np.sin(0.62 * s + 1.1 * w + 0.3) + 0.8 * np.sin(1.05 * s - 0.7 * w + 2.1)
         + 0.55 * np.sin(0.35 * s + 1.9 * w - 0.9) + 0.35 * np.cos(1.6 * s + 0.4 * w))
    return ss(-0.06, 0.06, f)   # 1 -> Ocean Grey, 0 -> Dark Green (soft sprayed edge)

def upper_col(s, w):
    k = camo(s, w)[..., None]; return DG * (1 - k) + OG * k

img = np.zeros((N, N, 3))
# ---- top
X, Y = np.meshgrid(XMIN + tq * XR, YMIN + (1 - tq) * YR)
S = S0 - X
col = upper_col(S, Y)
band = (ss(7.43, 7.46, S) * ss(7.94, 7.91, S) * (np.abs(Y) < hw(S) + 0.03))[..., None]
col = col * (1 - band) + SKY * band
le = sle(np.abs(Y)); yel = ((S > le - 0.05) & (S < le + 0.12) & (np.abs(Y) > 2.85) & (np.abs(Y) < 5.2))[..., None]
col = np.where(yel, YEL, col)
img[0:Q, 0:Q] = col
# ---- bottom
col = np.ones_like(col) * MSG
band = (ss(7.43, 7.46, S) * ss(7.94, 7.91, S) * (np.abs(Y) < hw(S) + 0.03))[..., None]
col = col * (1 - band) + SKY * band
col = np.where(yel, YEL, col)
img[0:Q, Q:N] = col
# ---- sides
def zdem(s): return np.interp(s, [0.6, 2.5, 4.5, 6.5, 8.6, 9.5], [-0.06, -0.24, -0.33, -0.22, -0.02, 0.02])
def side_img(Xs, Zs, sign):
    S = S0 - Xs; H = hw(S); T = top(S)
    w = sign * (H + np.maximum(0, T - Zs))
    up = ss(-0.015, 0.015, Zs - zdem(S))[..., None]
    c = upper_col(S, w) * up + MSG * (1 - up)
    band = (ss(7.43, 7.46, S) * ss(7.94, 7.91, S))[..., None]
    c = c * (1 - band) + SKY * band
    # exhaust staining aft of the stacks
    st = (ss(0.9, 1.3, S) * ss(3.4, 1.8, S) * ss(-0.22, -0.02, Zs) * ss(0.20, 0.06, Zs))[..., None] * 0.55
    c = c * (1 - st) + np.array([38, 36, 34.]) * st
    return c
Xs, Zs = np.meshgrid(XMIN + tq * XR, ZMIN + (1 - tq) * ZR)
img[Q:N, 0:Q] = side_img(Xs, Zs, -1)
Xl, Zl = np.meshgrid(XMAX - tq * XR, ZMIN + (1 - tq) * ZR)
img[Q:N, Q:N] = side_img(Xl, Zl, 1)

im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')
noise = Image.effect_noise((N, N), 22).convert('L').filter(ImageFilter.GaussianBlur(1.5))
im = Image.blend(im, Image.merge('RGB', [noise] * 3), 0.045)
dr = ImageDraw.Draw(im, 'RGBA')

def P_top(s, y): x = S0 - s; return (Q * (m + (1 - 2 * m) * (x - XMIN) / XR), Q * (1 - (m + (1 - 2 * m) * (y - YMIN) / YR)))
def P_bot(s, y): u, v = P_top(s, y); return (u + Q, v)
def P_sr(s, z): x = S0 - s; return (Q * (m + (1 - 2 * m) * (x - XMIN) / XR), Q + Q * (1 - (m + (1 - 2 * m) * (z - ZMIN) / ZR)))
def P_sl(s, z): x = S0 - s; return (Q + Q * (m + (1 - 2 * m) * (XMAX - x) / XR), Q + Q * (1 - (m + (1 - 2 * m) * (z - ZMIN) / ZR)))
LINE = (28, 30, 30, 75); LINE2 = (28, 30, 30, 45)

# fuselage frames and cowling panels (top + bottom)
for P in (P_top, P_bot):
    for s in (0.95, 2.42, 3.62, 5.30, 6.05, 6.80, 7.43, 7.94, 8.45):
        h = float(hw(s)) * 0.98; dr.line([P(s, -h), P(s, h)], fill=LINE, width=2)
    for sg in (1, -1):
        dr.line([P(0.95, sg * 0.2), P(2.42, sg * 0.24)], fill=LINE2, width=1)
        # wing: front spar, rear spar, gun-bay covers, inboard root fillet line
        ys = np.linspace(0.45, 5.3, 40)
        for f in (0.25, 0.65):
            dr.line([P(float(sle(y) + f * wch(y)), sg * y) for y in ys], fill=LINE2, width=1)
        for (y0, y1, a, b) in ((1.75, 2.25, 0.12, 0.42), (2.35, 2.95, 0.12, 0.42), (3.05, 3.6, 0.15, 0.40)):
            pts = [P(float(sle(y0) + a * wch(y0)), sg * y0), P(float(sle(y1) + a * wch(y1)), sg * y1),
                   P(float(sle(y1) + b * wch(y1)), sg * y1), P(float(sle(y0) + b * wch(y0)), sg * y0)]
            dr.polygon(pts, outline=LINE)
        dr.line([P(float(sle(y) + 0.035), sg * y) for y in np.linspace(0.5, 2.8, 20)], fill=LINE2, width=1)
# split flaps (underside), wheel wells with retracted wheels, gun ejector slots
for sg in (1, -1):
    pts = [P_bot(float(sle(y) + 0.78 * wch(y)), sg * y) for y in np.linspace(0.45, 3.0, 15)]
    pts += [P_bot(float(sle(y) + 0.99 * wch(y)), sg * y) for y in np.linspace(3.0, 0.45, 15)]
    dr.polygon(pts, outline=LINE)
    c = P_bot(3.25, sg * 0.98); a = P_bot(3.25 - 0.36, sg * 0.98); b = P_bot(3.25, sg * (0.98 + 0.33))
    rx = abs(a[0] - c[0]); ry = abs(b[1] - c[1])
    dr.ellipse([c[0] - rx, c[1] - ry, c[0] + rx, c[1] + ry], fill=(52, 55, 54, 255), outline=LINE)
    dr.ellipse([c[0] - rx * 0.8, c[1] - ry * 0.75, c[0] + rx * 0.8, c[1] + ry * 0.75], fill=(26, 26, 26, 255))
    dr.ellipse([c[0] - rx * 0.28, c[1] - ry * 0.25, c[0] + rx * 0.28, c[1] + ry * 0.25], fill=(80, 82, 80, 255))
    for (y, s) in ((2.0, 3.25), (2.6, 3.25)):
        a = P_bot(s, sg * (y - 0.06)); b = P_bot(s + 0.12, sg * (y + 0.06)); dr.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=(30, 30, 30, 200))
# navigation lights at the wing tips (red port = +y, green starboard = -y)
for (sg, c) in ((1, (200, 40, 40, 255)), (-1, (40, 170, 70, 255))):
    for P in (P_top, P_bot):
        a = P(float(sle(5.55) + 0.03), sg * 5.48); b = P(float(sle(5.55) + 0.15), sg * 5.6)
        dr.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=c)

try:
    FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; ImageFont.truetype(FB, 20)
except Exception:
    FB = None
def text_world(P, txt, s, z, h_m, rgba, direction):
    """draw text at true world proportions on a side quadrant (s: centre station, z: centre height, h_m: letter height)"""
    font = ImageFont.truetype(FB, 200) if FB else ImageFont.load_default()
    l, t, r, b = font.getbbox(txt); w_px0, h_px0 = r - l, b - t
    tile = Image.new('RGBA', (w_px0 + 20, h_px0 + 20), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((10 - l, 10 - t), txt, font=font, fill=rgba)
    w_m = h_m * w_px0 / h_px0
    a = P(s - w_m / 2, z + h_m / 2); b = P(s + w_m / 2, z - h_m / 2)
    W = int(round(abs(b[0] - a[0]) * (w_px0 + 20) / w_px0)); Hh = int(round(abs(b[1] - a[1]) * (h_px0 + 20) / h_px0))
    tile = tile.resize((max(W, 1), max(Hh, 1)), Image.LANCZOS)
    cx = (a[0] + b[0]) / 2; cy = (a[1] + b[1]) / 2
    im.alpha_composite(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2))) if im.mode == 'RGBA' else im.paste(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)

dr2 = ImageDraw.Draw(im, 'RGBA')
SKYC = (183, 195, 160, 255)
for P in (P_sr, P_sl):
    # side panel lines: cowling, firewall, frames
    for s in (0.95, 2.42, 3.62, 5.30, 6.05, 6.80, 8.45):
        dr2.line([P(s, -float(np.interp(s, fs, fbot)) * 0.95), P(s, float(top(s)) * 0.95)], fill=LINE, width=2)
    dr2.line([P(0.95, 0.22), P(2.42, 0.25)], fill=LINE2, width=1)
    dr2.line([P(0.95, -0.30), P(2.42, -0.36)], fill=LINE2, width=1)
    # small stencil blocks (unreadable at game distance)
    for (s, z) in ((2.9, 0.05), (6.2, -0.30), (8.3, 0.05)):
        a = P(s - 0.09, z + 0.02); b = P(s + 0.09, z - 0.02)
        dr2.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=(30, 32, 30, 110))
# cockpit access door on the port side
a = P_sl(3.98, 0.50); b = P_sl(4.72, 0.12); dr2.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], outline=LINE, width=2)
# fictional squadron code (Sky, ~0.46 m letters) and serial (black, 0.2 m)
text_world(P_sl, 'SC', 5.85, 0.05, 0.46, SKYC, 1); text_world(P_sl, 'V', 7.0, 0.0, 0.46, SKYC, 1)
text_world(P_sr, 'V', 5.85, 0.05, 0.46, SKYC, -1); text_world(P_sr, 'SC', 7.0, 0.0, 0.46, SKYC, -1)
for P in (P_sr, P_sl):
    text_world(P, 'SC501', 8.32, 0.20, 0.13, (20, 20, 20, 235), 0)
im = im.convert('RGB')
im.save('/mnt/user-data/outputs/spit_livery.png', optimize=True)
im.resize((1024, 1024)).save('/tmp/spit_livery_small.png')
print('ok')
