# -*- coding: utf-8 -*-
"""
==========================================================================
  SQUIRREL VALENTINE  -  soc cung thu to tinh bang mui ten trai tim
==========================================================================
Cai dat :  pip install pygame numpy        (hoac: uv add pygame numpy)
Chay    :  python 11_squirrel_valentine.py

CAU CHUYEN
  1. Con soc cute chay tu mep trai vao, duoi to phe phay.
  2. Tren troi co buc thu phong bi troi lo lung o goc phai.
  3. Soc keo cay cung theo VAT LY THAT (day cang hinh chu V, mui ten
     truot nguoc theo diem nock, giu nhip roi buong) va ban 3 mui ten.
  4. Phat 1, 2 TRUOT (phat 1 luot ben tren thư, đap xa ben phai; phat 2
     cam xuong co truoc thư).
  5. Phat 3 TRUNG con dau tam thu -> nap phong bi ven mo, giay truot ra
     lo dong chu "Lam nguoi yeu ... minh nha!" kem trai tim dap.
  6. Hai nut YES / NO hien ra SAU KHI thu mo bay chu duoc. Bam NO -> nut
     NO lan tron sang cho khac, bam toi da 5 lan thi NO bien mat, chu YES
     phong to bang buc thu & buoc phai bam YES.
  7. Finale: trai tim 3D pha le bay xoay giua man, soc lai ban mui ten
     bay len, no tung thanh MUA HOA TRAI TIM + vong xung kich, chu to
     "I LOVE YOU" sang dan. Lap tuan hoan.

PHIM TAT
  R     : doi bang mau
  SPACE : tua nhanh toi buoc ke tiep (demo / test)
  H     : an/hien huong dan nho
  ESC   : thoat
"""
import math
import random
import sys

import numpy as np
import pygame

# ============================== CAU HINH ==============================
W, H = 1000, 700
FPS = 60
GROUND = H - 60                       # mep co tren mat dat

LX, LY = 500, 292                     # tâm bức thư (canh giữa trời)
ENV_W, ENV_H = 210, 132               # kích thước phong bì

STOP_X = 150                          # soc dung sau khi di vao (chan)
BOW_ORIGIN = (STOP_X + 46, GROUND - 118)   # tam cay cung khi ngam

G_FORCE = 420.0                       # trọng lực mũi tên (px/s^2)
ARROW_LEN = 110.0
PULL_TRAVEL = 56.0                    # quãng đường dây cung kéo ngược (px)

MAX_NO_DODGES = 5                     # toi da 5 lan bam NO thi no bien mat

# ============================== TIEN ICH ==============================
def clamp(v, a, b):
    return a if v < a else (b if v > b else v)


def lerp(a, b, t):
    return a + (b - a) * t


def ease_inout(t):
    return t * t * (3 - 2 * t)


def ease_out_back(t):
    c1, c3 = 1.70158, 2.70158
    t -= 1.0
    return 1.0 + c3 * t ** 3 + c1 * t ** 2


def hsv_to_rgb(h, s, v):
    h = (h % 360.0) / 60.0
    i = int(h)
    f = h - i
    p = v * (1 - s)
    q = v * (1 - s * f)
    t = v * (1 - s * (1 - f))
    i %= 6
    if i == 0:
        r, g, b = v, t, p
    elif i == 1:
        r, g, b = q, v, p
    elif i == 2:
        r, g, b = p, v, t
    elif i == 3:
        r, g, b = p, q, v
    elif i == 4:
        r, g, b = t, p, v
    else:
        r, g, b = v, p, q
    return int(r * 255), int(g * 255), int(b * 255)


def mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def draw_heart(surf, x, y, size, color, thickness=0, rot=0.0, pts=40):
    """Trai tim tham so (goc o (x,y)), size = ban kinh, rot radian."""
    k = size / 17.0
    out = []
    for i in range(pts):
        t = 2.0 * math.pi * i / pts
        px = 16.0 * math.sin(t) ** 3
        py = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t)
               - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        if rot:
            c, s = math.cos(rot), math.sin(rot)
            px, py = px * c - py * s, px * s + py * c
        out.append((x + px * k, y + py * k))
    if thickness <= 0:
        pygame.draw.polygon(surf, color, out)
    else:
        pygame.draw.polygon(surf, color, out, thickness)


def glow_sprite(color, radius=32, div=5):
    """Quang sang mem: ve vong tron nho roi smoothscale len kich thuoc."""
    s = pygame.Surface((div, div)).convert()
    s.fill((0, 0, 0))
    pygame.draw.circle(s, color, (div // 2, div // 2), div // 2)
    s.set_colorkey((0, 0, 0))
    return pygame.transform.smoothscale(s, (radius * 2, radius * 2))


# ============================== BANG MAU ==============================
THEMES = [
    dict(name="ROSE DUSK", sky_top=(44, 26, 60), sky_mid=(140, 66, 114),
         sky_lo=(252, 176, 186), ground=(100, 54, 104), ground_hi=(184, 112, 156),
         ground_dark=(52, 28, 62), glow=(255, 178, 206), heart=(255, 120, 156),
         hue0=340, sat=0.86, text=(255, 236, 242)),
    dict(name="GOLDEN HOUR", sky_top=(52, 32, 58), sky_mid=(168, 96, 70),
         sky_lo=(254, 202, 122), ground=(96, 60, 76), ground_hi=(186, 140, 108),
         ground_dark=(50, 32, 50), glow=(255, 222, 142), heart=(255, 176, 112),
         hue0=26, sat=0.86, text=(255, 248, 228)),
    dict(name="VIOLET LOVE", sky_top=(44, 30, 66), sky_mid=(114, 70, 166),
         sky_lo=(220, 164, 240), ground=(86, 54, 110), ground_hi=(146, 114, 196),
         ground_dark=(46, 28, 68), glow=(238, 182, 255), heart=(232, 160, 255),
         hue0=276, sat=0.82, text=(252, 240, 255)),
]


def make_background(th):
    """Troi gradien 3 lop (hoang hon) + sanh khi nau + vi dao sang dia."""
    c0 = np.array(th["sky_top"], dtype=np.float32)
    c1 = np.array(th["sky_mid"], dtype=np.float32)
    c2 = np.array(th["sky_lo"], dtype=np.float32)
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)
    a = np.clip(yy / 0.55, 0, 1)
    b = np.clip((yy - 0.55) / 0.45, 0, 1)
    m = (yy >= 0.55).astype(np.float32)
    col = (c0 + (c1 - c0) * a[:, None]) * (1 - m[:, None]) + \
          (c1 + (c2 - c1) * b[:, None]) * m[:, None]
    arr = np.repeat(np.clip(col, 0, 255).astype(np.uint8)[None, :, :], W, axis=0)
    bg = pygame.Surface((W, H)).convert()
    pygame.surfarray.blit_array(bg, arr)

    # lớp phủ: vầng sáng chân trời (trung tâm) + vài tán quầng rất nhẹ
    ov = pygame.Surface((W, H)).convert_alpha()
    ov.fill((0, 0, 0, 0))
    hz = th["glow"]
    for i in range(4):                     # vầng sáng lớn đối xứng gần chân trời
        rad = 90 + i * 70
        s = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*hz, int(34 - 8 * i)), (rad, rad), rad)
        ov.blit(s, (W // 2 - rad, GROUND - rad + 8))
    rng = random.Random(11)
    for _ in range(16):                    # đốm sáng rất nhẹ, nền không nhiễu
        x = rng.randint(0, W); y = rng.randint(0, GROUND - 200)
        rad = rng.randint(14, 40)
        k = rng.uniform(0.05, 0.12)
        s = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*hz, int(255 * k)), (rad, rad), rad)
        ov.blit(s, (x - rad, y - rad))
    bg.blit(ov, (0, 0))

    # sao thưa, đều nhau thay vì rải lộn xộn
    rng = random.Random(13)
    for i in range(70):
        x = (i * 73 + rng.randint(0, 30)) % W
        y = (i * 47 + rng.randint(0, 20)) % (GROUND - 150)
        rng_ = random.Random(i)
        k = rng_.uniform(0.45, 1.0)
        pygame.draw.circle(bg, (int(250 * k), int(248 * k), int(255 * k)),
                           (x, y), 1)
    return bg


def make_ground(th):
    """Doi thoai thoai nhe + vien sang chan troi, gap toi dan ve phia duoi."""
    g = pygame.Surface((W, H)).convert()
    g.fill((0, 0, 0))
    base, hi, dark = th["ground"], th["ground_hi"], th["ground_dark"]
    rng = random.Random(7)

    def crest(x, top, amp, ph):
        return top + amp * math.sin(x * 0.009 + ph) + \
            amp * 0.4 * math.sin(x * 0.019 + ph * 2.1)

    def mound(top, amp, ph, col, step=7):
        pts = [(0, H - 1)]
        for x in range(0, W + step, step):
            pts.append((x, crest(x, top, amp, ph)))
        pts.append((W - 1, H - 1))
        pygame.draw.polygon(g, col, pts)

    # 3 gò lồng nhau: gò xa sáng, gò gần tối (giống hoàng hôn)
    mound(GROUND + 14, 8, 1.2, base)
    mound(GROUND + 42, 12, 3.5, mix(base, hi, 0.20))
    mound(GROUND + 78, 10, 5.6, dark)

    # viền sáng nơi vầng hoàng hôn gặp đất (gò gần chân trời nhất)
    top, amp, ph = GROUND + 14, 8, 1.2
    rim = mix(hi, (255, 255, 255), 0.45)
    for x in range(0, W, 3):
        y = crest(x, top, amp, ph)
        pygame.draw.circle(g, rim, (x, int(y)), 2)

    # ngọn cỏ thưa, tối, hoà vào nền
    for _ in range(70):
        x = rng.randint(0, W)
        y = crest(x, GROUND + 42, 12, 3.5) + rng.uniform(2, 30)
        h = rng.uniform(4, 8)
        c = mix(hi, dark, 0.6)
        pygame.draw.line(g, c, (x, y), (x, y - h), 1)
    # vài bông hoa nhỏ đúng tông tim
    for _ in range(14):
        x = rng.randint(0, W)
        y = crest(x, GROUND + 42, 12, 3.5) + rng.uniform(6, 34)
        pygame.draw.circle(g, mix(th["heart"], dark, 0.3),
                           (x, int(y)), 2)
    return g


# ============================== PHONG CHU ==============================
def load_font(size, bold=True):
    path = pygame.font.match_font("arial")
    if not path:
        path = pygame.font.match_font("segoeui") or pygame.font.get_default_font()
    f = pygame.font.Font(path, int(size))
    if bold:
        f.set_bold(True)
    return f


# ============================== CUNG VA MUI TEN (vat ly) ==============================
def bow_geometry(gx, gy, ang, pull):
    """Cây cung trong hệ tọa độ địa phương:
       trục x quay theo hướng ngắm (+u), trục y là thân cung (tương ứng +p).
    Khi pull 0->1: dây cung (nock) lui ra sau theo -u; khi thân cung giữ cố
    định ở grip (gx,gy) thì 2 đầu cung cong lui theo sau, góc kéo dây mở rộng.
    Trả về: tip1, tip2, nock, (ux,uy), (px,py), grip."""
    ux, uy = math.cos(ang), math.sin(ang)
    px_, py_ = -math.sin(ang), math.cos(ang)
    flex = PULL_TRAVEL * pull * 0.6
    LEN = 84.0
    tip1 = (gx + px_ * LEN - ux * flex, gy + py_ * LEN - uy * flex)
    tip2 = (gx - px_ * LEN - ux * flex, gy - py_ * LEN - uy * flex)
    nock = (gx - ux * (14.0 + PULL_TRAVEL * pull),
            gy - uy * (14.0 + PULL_TRAVEL * pull))
    return tip1, tip2, nock, (ux, uy), (px_, py_), (gx, gy)


def draw_bow(surf, geom, bow_col=(126, 74, 40), string_col=(205, 210, 226)):
    tip1, tip2, nock, (ux, uy), (px, py), (gx, gy) = geom
    # thân cung: cung lưới qua 2 đầu, góc cong tăng theo độ kéo sao cho điểm
    # giữa thân cung luôn nằm ngay tại tay cầm (không bị "trôi" khi giương)
    mid = ((tip1[0] + tip2[0]) / 2, (tip1[1] + tip2[1]) / 2)
    flex = (mid[0] - gx) * ux + (mid[1] - gy) * uy   # <0 khi dây kéo về sau
    bulge = -flex + 10.0
    pts = []
    for b in (-1.0, -0.5, 0.0, 0.5, 1.0):
        qx = tip1[0] + (tip2[0] - tip1[0]) * (b + 1) / 2
        qy = tip1[1] + (tip2[1] - tip1[1]) * (b + 1) / 2
        bb = bulge * (1 - b * b)
        pts.append((qx + ux * bb, qy + uy * bb))
    pygame.draw.lines(surf, (92, 48, 22), False, pts, 7)
    pygame.draw.lines(surf, bow_col, False, pts, 4)
    # dây cung 2 đoạn: tip1 - nock - tip2
    n1 = (int(tip1[0]), int(tip1[1])); n3 = (int(tip2[0]), int(tip2[1]))
    n2 = (int(nock[0]), int(nock[1]))
    pygame.draw.line(surf, string_col, n1, n2, 3)
    pygame.draw.line(surf, string_col, n2, n3, 3)


def draw_arrow(surf, tipx, tipy, ang, len_=ARROW_LEN,
               shaft=(190, 170, 150), feather=(235, 120, 70),
               heart=(255, 90, 130), heart2=(255, 60, 100)):
    """Mui ten, da qua: tip = daumui ten o (tipx, tipy), truc quay theo ang."""
    ux, uy = math.cos(ang), math.sin(ang)
    tailx, taily = tipx - ux * len_, tipy - uy * len_
    pygame.draw.line(surf, shaft, (int(tailx), int(taily)),
                     (int(tipx), int(tipy)), 4)
    # dùi bên (2 cánh)
    for side in (-1, 1):
        bx, by = tailx + ux * 8, taily + uy * 8
        pygame.draw.polygon(surf, feather, [
            (int(bx), int(by)),
            (int(bx - ux * 20 + side * uy * 12), int(by - uy * 20 - side * ux * 12)),
            (int(bx - ux * 4 + side * uy * 4), int(by - uy * 4 - side * ux * 4))])
    # đầu mũi tên kim loại + lõi tim phát sáng
    head_pts = [(int(tipx), int(tipy))]
    for side in (1, -1):
        head_pts.append((int(tipx - ux * 16 + side * uy * 8),
                         int(tipy - uy * 16 - side * ux * 8)))
    pygame.draw.polygon(surf, (225, 215, 205), head_pts)
    pg = 14.0
    glow = pygame.Surface((int(pg * 4), int(pg * 4))).convert_alpha()
    gx = int(pg * 2); gy = int(pg * 2)
    pygame.draw.circle(glow, (255, 120, 160), (gx, gy), int(pg * 1.8))
    surf.blit(glow, (int(tipx) - gx, int(tipy) - gy),
              special_flags=pygame.BLEND_RGB_ADD)
    draw_heart(surf, tipx, tipy, pg, heart)
    draw_heart(surf, tipx - 2, tipy - 2, pg * 0.55, heart2)


# ============================== CON SOC ==============================
class Squirrel:
    """Soc ve thu cong (khong dung anh). Doc tu ban than qua self.pose /
    self.expr / self.pull / self.aim_pts (vi tri cung va nock)."""
    SKIN = (224, 150, 76)
    SKIN_D = (164, 104, 48)
    BELLY = (255, 234, 214)
    TIP = (255, 249, 234)
    TW = (74, 44, 22)
    PINK = (255, 150, 178)

    def __init__(self):
        self.x = -70.0
        self.walk_ph = 0.0
        self.pose = "walk"            # walk | idle | aim | sad
        self.expr = "happy"           # happy | concentrate | sad | giggle
        self.ear_droop = 0.0
        self.blink = 0.0
        self.bob = 0.0
        self.pull = 0.0
        self.aim = None               # (grip, nock, ux, uy)

    # -------------------- TIỆN --------------------
    def _tail(self, surf, fx, t, sway):
        bx, by = fx - 11, GROUND - 48
        c, s = math.cos(sway), math.sin(sway)
        def pt(ang, r):
            ox = r * math.cos(ang)
            oy = r * math.sin(ang) * 0.92
            return int(bx + ox * c - oy * s), int(by + ox * s + oy * c)
        blobs = [(-2.15, 20, 18), (-2.70, 14, 16), (-3.10, 7, 15)]
        for ang, r, rr in blobs:
            px, py = pt(ang, r)
            pygame.draw.circle(surf, self.SKIN_D, (px + 3, py + 3), rr)
        for k, (ang, r, rr) in enumerate(blobs):
            col = self.SKIN if k < 2 else mix(self.SKIN, self.TIP, (k - 1) * 0.6)
            pygame.draw.circle(surf, col, pt(ang, r), rr)
        tx, ty = pt(-3.25, 5)
        pygame.draw.circle(surf, self.TIP, (tx, ty), 13)
        pygame.draw.circle(surf, mix(self.TIP, (255, 255, 255), 0.5), (tx, ty), 5)
        for da in (-0.5, 0.0, 0.5):
            px, py = pt(-3.25 + da, 7)
            pygame.draw.circle(surf, self.TIP, (px, py), 4)

    def _legs(self, surf, fx, t):
        step = 0 if self.pose == "walk" else 1.0
        ph = self.walk_ph if self.pose == "walk" else math.pi / 2
        for back, kf in ((False, 1), (True, -1)):
            lx = fx - 2 + kf * 3
            s1 = math.sin(ph + (0 if back else math.pi)) * 7 * step
            pygame.draw.line(surf, self.SKIN_D, (int(lx), int(GROUND - 20)),
                             (int(lx + s1), int(GROUND - 6)), 6)
            pygame.draw.ellipse(surf, self.TW,
                                (int(lx + s1 - 6), int(GROUND - 7), 12, 6))
            pygame.draw.ellipse(surf, mix(self.TW, (150, 96, 56), 0.45),
                                (int(lx + s1 - 6), int(GROUND - 8), 10, 3))

    # -------------------- VẼ --------------------
    def draw(self, surf, t):
        fx = self.x
        bob = self.bob
        tail_sway = math.sin(t * 2.1) * 0.14
        if self.pose == "walk":
            tail_sway += 0.25 * math.sin(self.walk_ph * 1.3)
        self._tail(surf, fx, t, tail_sway)

        self._legs(surf, fx, t)

        # bóng đổ mềm dưới chân
        pygame.draw.ellipse(surf, mix(self.SKIN_D, (20, 8, 20), 0.5),
                            (int(fx - 21), int(GROUND - 4), 42, 5))

        # thân tròn mũm mĩm
        pygame.draw.ellipse(surf, self.SKIN_D,
                            (int(fx - 19), int(GROUND - 69 + bob), 36, 48))
        pygame.draw.ellipse(surf, self.SKIN,
                            (int(fx - 18), int(GROUND - 67 + bob), 34, 45))
        pygame.draw.ellipse(surf, self.BELLY,
                            (int(fx - 5), int(GROUND - 63 + bob), 22, 36))
        pygame.draw.ellipse(surf, mix(self.BELLY, (255, 255, 255), 0.55),
                            (int(fx + 3), int(GROUND - 58 + bob), 8, 17))

        # tay trước (ôm cung / khoanh tay)
        shoulder_f = (fx + 2, GROUND - 66 + bob)
        shoulder_b = (fx - 4, GROUND - 65 + bob)
        if self.aim and self.pose in ("aim", "walk"):
            gX, gY = self.aim[0]
            pygame.draw.line(surf, self.SKIN_D,
                             (int(shoulder_f[0] + 1), int(shoulder_f[1] + 1)),
                             (int(gX) + 1, int(gY) + 1), 6)
            pygame.draw.line(surf, self.SKIN,
                             (int(shoulder_f[0]), int(shoulder_f[1])),
                             (int(gX), int(gY)), 5)
            pygame.draw.circle(surf, self.PINK, (int(gX), int(gY)), 5)
            pygame.draw.circle(surf, mix(self.PINK, (255, 255, 255), 0.35),
                               (int(gX), int(gY)), 2)
        else:
            pygame.draw.line(surf, self.SKIN_D,
                             (int(shoulder_f[0] + 1), int(shoulder_f[1] + 1)),
                             (int(fx + 15), int(GROUND - 55 + bob)), 6)
            pygame.draw.line(surf, self.SKIN, shoulder_f,
                             (int(fx + 14), int(GROUND - 56 + bob)), 5)
            pygame.draw.circle(surf, self.PINK, (int(fx + 15), int(GROUND - 57 + bob)), 5)

        # đầu to dễ thương
        hx, hy = fx - 1, GROUND - 84 + bob
        pygame.draw.circle(surf, self.SKIN_D, (int(hx + 2), int(hy + 2)), 18)
        pygame.draw.circle(surf, self.SKIN, (int(hx), int(hy)), 18)
        # chỏm lông xù trên đầu
        for dx, dy, r in ((-7, -14, 4), (-3, -17, 4), (2, -15, 4)):
            pygame.draw.circle(surf, mix(self.SKIN, self.TIP, 0.3),
                               (int(hx + dx), int(hy + dy)), r)
        # tai nhỏ, vành trong hồng, đầu tai có túm lông
        droop = 8 * self.ear_droop
        for side in (1, -1):
            ex, ey = hx - 2 + side * 6, hy - 11
            dx_, dy_ = ex - 4 + side * 2, ey - 11 + droop
            pygame.draw.polygon(surf, self.SKIN_D,
                                [(int(ex - 1), int(ey + 1)), (int(dx_ + 1), int(dy_ + 1)),
                                 (int(ex + 3), int(ey + 5))])
            pygame.draw.polygon(surf, self.SKIN,
                                [(int(ex), int(ey)), (int(dx_), int(dy_)),
                                 (int(ex + 4), int(ey + 6))])
            pygame.draw.polygon(surf, self.PINK,
                                [(int(ex + 2), int(ey + 1)), (int(dx_ + 2), int(dy_ + 1)),
                                 (int(ex + 3), int(ey + 5))])
            tx_, ty_ = dx_ - side * 2, dy_ + 4
            pygame.draw.line(surf, self.TW, (int(tx_), int(ty_)),
                             (int(tx_ - side * 3), int(ty_ - 4)), 2)

        # mõm nhỏ + mũi đen bóng
        pygame.draw.ellipse(surf, self.BELLY, (int(hx + 5), int(hy - 2), 15, 12))
        pygame.draw.circle(surf, self.TW, (int(hx + 19), int(hy + 3)), 3)
        pygame.draw.circle(surf, (255, 255, 255), (int(hx + 21), int(hy + 2)), 1)
        # râu mảnh
        pygame.draw.line(surf, mix(self.TW, (255, 255, 255), 0.4),
                         (int(hx + 20), int(hy + 4)), (int(hx + 30), int(hy + 1)), 1)
        pygame.draw.line(surf, mix(self.TW, (255, 255, 255), 0.4),
                         (int(hx + 20), int(hy + 6)), (int(hx + 30), int(hy + 8)), 1)

        # má hồng rực
        pygame.draw.circle(surf, self.PINK, (int(hx + 8), int(hy + 9)), 4)
        pygame.draw.circle(surf, mix(self.PINK, (255, 255, 255), 0.35),
                           (int(hx + 7), int(hy + 8)), 2)

        # mắt to tròn long lanh (2 ánh + 1 gợn)
        eyes = [(hx + 8, hy - 2, 6.0), (hx + 14, hy + 1, 6.0)]
        for exi, eyi, r in eyes:
            r = r * (1.0 - 0.8 * self.blink)
            pygame.draw.circle(surf, (66, 40, 30), (int(exi + 1), int(eyi + 1)), int(r + 2))
            pygame.draw.circle(surf, (255, 255, 255), (int(exi), int(eyi)), int(r + 2))
            pygame.draw.circle(surf, (36, 22, 18),
                               (int(exi + r * 0.25), int(eyi + r * 0.15)), int(r * 0.68))
            pygame.draw.circle(surf, (255, 255, 255),
                               (int(exi + r * 0.55), int(eyi - r * 0.45)), max(2, int(r * 0.3)))
            pygame.draw.circle(surf, (255, 255, 255),
                               (int(exi - r * 0.4), int(eyi + r * 0.35)), max(1, int(r * 0.16)))

        # lông mày / miệng theo biểu cảm
        if self.expr == "sad":
            pygame.draw.line(surf, self.TW, (int(hx + 3), int(hy - 10)),
                             (int(hx + 8), int(hy - 8)), 2)
            pygame.draw.line(surf, self.TW, (int(hx + 10), int(hy - 7)),
                             (int(hx + 16), int(hy - 10)), 2)
            pts = [(hx + 8, hy + 11), (hx + 11, hy + 13), (hx + 14, hy + 11)]
            pygame.draw.lines(surf, self.TW, False, pts, 2)
        elif self.expr == "concentrate":
            pygame.draw.line(surf, self.TW, (int(hx + 3), int(hy - 10)),
                             (int(hx + 9), int(hy - 11)), 2)
            pygame.draw.line(surf, self.TW, (int(hx + 10), int(hy - 7)),
                             (int(hx + 16), int(hy - 10)), 2)
            pygame.draw.line(surf, self.TW, (int(hx + 9), int(hy + 10)),
                             (int(hx + 10), int(hy + 9)), 2)
        elif self.expr == "giggle":
            for ex1, ey1 in ((hx + 8, hy - 2), (hx + 14, hy + 1)):
                pygame.draw.arc(surf, self.TW, (int(ex1 - 3), int(ey1 - 2), 6, 4),
                                math.pi, 2 * math.pi, 2)
            pygame.draw.circle(surf, self.PINK, (int(hx + 10), int(hy + 11)), 3)
        else:
            pts = [(hx + 7, hy + 9), (hx + 10, hy + 8), (hx + 13, hy + 9)]
            pygame.draw.lines(surf, self.TW, False, pts, 2)

        # tay sau (vẽ sau đầu): chạm nock khi đang kéo
        if self.aim and self.pose in ("aim", "walk"):
            nX, nY = self.aim[1]
            pygame.draw.line(surf, self.SKIN_D,
                             (int(shoulder_b[0] + 1), int(shoulder_b[1] + 1)),
                             (int(nX) + 1, int(nY) + 1), 6)
            pygame.draw.line(surf, self.SKIN,
                             (int(shoulder_b[0]), int(shoulder_b[1])),
                             (int(nX), int(nY)), 5)
            pygame.draw.circle(surf, self.PINK, (int(nX), int(nY)), 5)
            pygame.draw.circle(surf, mix(self.PINK, (255, 255, 255), 0.35),
                               (int(nX), int(nY)), 2)


# ============================== BỨC THƯ ==============================
class Letter:
    """Phong bi + nap lat mo + giay truot ra de lo dong chu."""
    ENV = (246, 228, 210)
    ENV_D = (198, 162, 144)
    PAPER = (255, 251, 243)
    PAPER_D = (224, 206, 188)

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.hit = False
        self.wob = 0.0          # thời gian rung (sau khi trúng)
        self.wob_amp = 0.0
        self.open_t = 0.0       # 0..1 độ mở nắp
        self.reveal = 0.0       # 0..1 phần giấy lộ ra
        self.text_surf = None
        self.timer = 0.0
        self.closing = False    # thư đang KHÉP lại
        self.closed = False     # thư đã khép hẳn (không mở lại)
        self.pop = 1.0          # 0..1 hiệu ứng "bung" thư mới

    def hit_letter(self):
        self.hit = True
        self.wob = 0.9
        self.wob_amp = 9.0

    def update(self, dt):
        self.timer += dt
        if self.pop < 1.0:
            self.pop = min(1.0, self.pop + dt / 0.5)
        if not self.hit or self.closed:
            return
        if self.wob > 0:
            self.wob -= dt
        else:
            if self.closing:
                # khép nắp lại + giấy rút vào
                if self.open_t > 0.0:
                    self.open_t = max(0.0, self.open_t - dt / 1.1)
                self.reveal = max(0.0, min(self.reveal,
                                            (self.open_t - 0.55) / 0.45))
                if self.open_t <= 0.0 and self.reveal <= 0.0:
                    self.closing = False
                    self.closed = True
            else:
                if self.open_t < 1.0:
                    self.open_t += dt / 2.2
                    if self.open_t >= 1.0 - 1e-9:
                        self.open_t = 1.0
                target = (self.open_t - 0.55) / 0.45
                self.reveal = min(1.0, max(self.reveal, target))
                if target >= 1.0 - 1e-9:
                    self.reveal = 1.0

    def begin_close(self):
        self.closing = True
        self.closed = False

    def begin_open(self):
        self.hit = True
        self.closed = False

    def begin_pop(self):
        self.pop = 0.0

    @property
    def open(self):
        return self.open_t >= 1.0 and self.reveal >= 1.0

    def draw(self, surf, th):
        x, y = self.x, self.y
        if self.wob > 0:
            rot = math.sin(self.timer * 26) * self.wob_amp * (self.wob / 0.9)
            x, y = x + math.sin(self.timer * 30) * self.wob_amp * 0.35 * (self.wob / 0.9), y
        else:
            rot = 0.0
        scale = 1.25 * ease_out_back(min(1.0, self.pop))
        hw, hh = ENV_W / 2.0, ENV_H / 2.0
        top, left = y - hh, x - hw

        phi = math.pi * ease_inout(min(1.0, self.open_t * 1.4))
        flap_up = phi > math.pi / 2

        # render vào surface tạm rồi xoay/phóng to cho hiệu ứng "pop"
        pad = 40
        pw, ph = int(ENV_W) + pad * 2, int(ENV_H * 2.6) + pad * 2
        tmp = pygame.Surface((pw, ph), pygame.SRCALPHA)
        cx, cy = pw / 2, ph / 2

        def m(px, py):
            return px - x + cx, py - y + cy

        # 1) nắp mở ra sau (ẩn sau thân) khi đã lật
        if flap_up:
            self._draw_flap(tmp, cx, cy - hh, hw, hh, phi, m, th, draw_seal=not self.closed)

        # 2) thân phong bì
        sh = m(left + hw, top + 2 * hh + 13)
        pygame.draw.ellipse(tmp, mix((40, 16, 42), (0, 0, 0), 0.5),
                            (int(sh[0] - hw * 0.7), int(sh[1] - 6),
                             int(hw * 1.4), 12))
        body = [m(left, top), m(left + 2 * hw, top),
                m(left + 2 * hw, top + 2 * hh), m(left, top + 2 * hh)]
        pygame.draw.polygon(tmp, self.ENV, body)
        pygame.draw.polygon(tmp, (248, 232, 206), body, 4)
        pygame.draw.polygon(tmp, (198, 162, 144), body, 2)
        # nếp gấp 4 góc về tâm
        for ex, ey in ((left, top), (left + 2 * hw, top),
                       (left, top + 2 * hh), (left + 2 * hw, top + 2 * hh)):
            pygame.draw.line(tmp, self.ENV_D, m(ex, ey), m(x, y), 1)
        # khe cài phong bì (envelope slot) + trang trí
        slot_h = max(4, int(8))
        slot_top = top + hh * 0.08
        pygame.draw.rect(tmp, (224, 190, 150), (m(left + 4, slot_top)[0], m(left, slot_top)[1], int(2*hw)-8, slot_h), border_radius=2)
        pygame.draw.rect(tmp, (182, 138, 104), (m(left + 4, slot_top)[0], m(left, slot_top)[1], int(2*hw)-8, slot_h), 1, border_radius=2)
        # tim nhỏ trên khe
        draw_heart(tmp, *m(x, slot_top + 2), 5, (242, 92, 128))
        # trái tim đại diện trên phong bì (nổi bật)
        if not flap_up or self.closed:
            hyh = top + hh * 1.0
            draw_heart(tmp, *m(x, hyh), 22, (255, 20, 70))
            draw_heart(tmp, *m(x, hyh), 15, (255, 160, 190))
            draw_heart(tmp, *m(x, hyh), 9, (255, 255, 255))

        # 3) giấy + chữ (hé mở từ miệng phong bì) — vẽ rõ hơn
        if self.text_surf is not None and self.open_t > 0.35:
            ph2 = self.text_surf.get_height()
            vis = int(ph2 * clamp(self.reveal, 0.0, 1.0))
            if vis > 0:
                r = self.text_surf.get_rect()
                r.height = vis
                sub = self.text_surf.subsurface(r)
                gy = top + hh - vis
                tx, ty = m(x - sub.get_width() / 2, gy)
                # nền giấy sáng rõ, viền nổi bật
                paper = pygame.Surface((sub.get_width() + 8, sub.get_height() + 8), pygame.SRCALPHA)
                pygame.draw.rect(paper, (255, 252, 245, 255), (0, 0, paper.get_width(), paper.get_height()), border_radius=8)
                pygame.draw.rect(paper, (222, 188, 156, 255), (0, 0, paper.get_width(), paper.get_height()), 3, border_radius=8)
                pygame.draw.rect(paper, (190, 146, 110, 255), (0, 0, paper.get_width(), paper.get_height()), 1, border_radius=8)
                paper.blit(sub, (4, 4))
                txp, typ = tx - 4, ty - 4
                # shadow + glow
                shad = pygame.Surface(paper.get_size(), pygame.SRCALPHA)
                pygame.draw.rect(shad, (0, 0, 0, 70), (0, 0, paper.get_width(), paper.get_height()), border_radius=8)
                tmp.blit(shad, (txp + 3, typ + 3))
                glow = paper.copy()
                glow.set_alpha(30)
                tmp.blit(glow, (txp - 2, typ - 2))
                tmp.blit(paper, (txp, typ))

        # 4) nắp chưa lật hẳn -> vẽ lên trên (kèm con dấu tim)
        if not flap_up:
            self._draw_flap(tmp, cx, cy - hh, hw, hh, phi, m, th, draw_seal=not self.closed)

        if scale != 1.0 or rot != 0.0:
            tmp = pygame.transform.rotozoom(tmp, -math.degrees(rot), scale)
        surf.blit(tmp, tmp.get_rect(center=(int(x), int(y))))

    def _draw_flap(self, surf, x, top, hw, hh, phi, rot_pt, th, draw_seal=True):
        # phi=0 ngửa đè lên thư; phi=pi lật ra sau (đỉnh lên trên)
        n = hh * math.cos(phi) * (1 if phi <= math.pi / 2 else -1)
        if abs(n) < 2:
            return
        l, r = (x - hw, top), (x + hw, top)
        apex = rot_pt(x, top + n)
        body = [rot_pt(*l), apex, rot_pt(*r)]
        pygame.draw.polygon(surf, self.ENV, body)
        pygame.draw.polygon(surf, self.ENV_D, body, 2)
        # chút sáng dọc nắp cho có chiều
        pygame.draw.line(surf, mix(self.ENV, (255, 255, 255), 0.4),
                         rot_pt(x - hw * 0.5, top + n * 0.2),
                         rot_pt(x, top + n * 0.75), 2)
        # con dấu tim ở gần mép nắp
        if draw_seal and not self.closed:
            sx, sy = rot_pt(x, top + n * 0.8)
            ss = 11 + 2.5 * math.sin(self.timer * 3)
            draw_heart(surf, sx, sy, ss + 3, mix(th["glow"], (70, 0, 26), 0.45))
            draw_heart(surf, sx, sy, ss, th["glow"])
            pygame.draw.circle(surf, (255, 255, 255),
                               (int(sx - ss * 0.25), int(sy - ss * 0.3)),
                               max(2, int(ss * 0.15)))


# ============================== TRÁI TIM 3D ==============================
def heart_f(x, y, z):
    a = x * x + 2.25 * y * y + z * z - 1.0
    return a ** 3 - (x * x) * (z ** 3) - 0.1125 * (y * y) * (z ** 3)


def sample_heart_shell(n, rng):
    pts = []
    tries = 0
    while len(pts) < n and tries < 80:
        tries += 1
        x = rng.uniform(-1.3, 1.3, 6000)
        y = rng.uniform(-0.85, 0.85, 6000)
        z = rng.uniform(-1.3, 1.4, 6000)
        ok = np.abs(heart_f(x, y, z)) < 0.05
        pts.append(np.stack([x[ok], y[ok], z[ok]], axis=1))
    pts = np.concatenate(pts, 0)
    if len(pts) > n:
        idx = rng.choice(len(pts), n, replace=False)
        pts = pts[idx]
    return pts.astype(np.float64)


def heart_normals(p, h=0.02):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]

    def fx(dx, dy, dz):
        return heart_f(x + dx, y + dy, z + dz)

    gx = (fx(h, 0, 0) - fx(-h, 0, 0)) / (2 * h)
    gy = (fx(0, h, 0) - fx(0, -h, 0)) / (2 * h)
    gz = (fx(0, 0, h) - fx(0, 0, -h)) / (2 * h)
    n = np.stack([gx, gy, gz], axis=1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return n


class Heart3D:
    def __init__(self, n=1400):
        rng = np.random.default_rng(5)
        self.pts = sample_heart_shell(n, rng)
        self.norm = heart_normals(self.pts)

    def draw(self, surf, cx, cy, scale, t, th, beat=1.0, alpha=1.0):
        pt = self.pts
        ca, sa = math.cos(t), math.sin(t)
        x = pt[:, 0] * ca - pt[:, 2] * sa
        z = pt[:, 0] * sa + pt[:, 2] * ca
        y = pt[:, 1]
        k = 1.0 / (1.0 + z * 0.22)
        sx = cx + x * scale * k
        sy = cy - y * scale * k * 0.82
        order = np.argsort(z)
        light = self.norm[:, 0] * 0.5 + self.norm[:, 1] * 0.35 + self.norm[:, 2] * 0.85
        spec = np.clip(self.norm[:, 2] - 0.55, 0.0, 1.0) * 0.5
        val = np.clip(0.34 + 0.66 * light + spec - z * 0.06, 0.0, 1.0)
        hue = (th["hue0"] - y * 26.0) % 360.0
        rgb = _hsl_to_rgb_vec(hue, val * th["sat"], val)
        cols = (rgb * 255.0).astype(int)
        xs = sx[order].astype(int)
        ys = sy[order].astype(int)
        rr = (1.6 - z[order] * 0.14) * 1.2
        for i in range(len(xs)):
            pygame.draw.circle(surf, (cols[i, 0], cols[i, 1], cols[i, 2]),
                               (xs[i], ys[i]), max(1, int(rr[i])))


def hu(i, hue, hs, val):
    a = hue[i]
    b = hsv_to_rgb(a, hs[i], min(1.0, val[i] + 0.05))
    return b


def _hsl_to_rgb_vec(h_deg, s, v):
    c = v * s
    hp = np.mod(h_deg / 60.0, 6.0)
    x = c * (1.0 - np.abs(np.mod(hp, 2.0) - 1.0))
    z = np.zeros_like(c)
    m = v - c
    r = np.select([hp < 1.0, hp < 2.0, hp < 3.0, hp < 4.0, hp < 5.0],
                  [c, x, z, z, x], default=c) + m
    g = np.select([hp < 1.0, hp < 2.0, hp < 3.0, hp < 4.0, hp < 5.0],
                  [x, c, c, x, z], default=z) + m
    b = np.select([hp < 1.0, hp < 2.0, hp < 3.0, hp < 4.0, hp < 5.0],
                  [z, z, x, c, c], default=x) + m
    return np.stack([r, g, b], axis=1)


# ============================== NÚT BẤM ==============================
class Button:
    def __init__(self, cx, cy, label, base_w, base_h):
        self.cx, self.cy = cx, cy
        self.label = label
        self.base_w, self.base_h = base_w, base_h
        self.scale = 1.0
        self.target = None          # (cx, cy) khi lẫn trốn
        self.hover = False
        self.visible = True
        self.fade = 1.0
        self.pop = 0.0              # hiệu ứng "bụp" khi doi

    def rect(self):
        w = self.base_w * self.scale
        h = self.base_h * self.scale
        return pygame.Rect(int(self.cx - w / 2), int(self.cy - h / 2),
                           int(w), int(h))

    def update(self, dt):
        if self.target and self.visible:
            a = min(1.0, dt * 7.0)
            if abs(self.cx - self.target[0]) > 1 or abs(self.cy - self.target[1]) > 1:
                self.cx += (self.target[0] - self.cx) * a
                self.cy += (self.target[1] - self.cy) * a
            else:
                self.target = None
        self.pop = max(0.0, self.pop - dt * 4.0)

    def draw(self, surf, fill, edge, glow_col):
        if not self.visible or self.fade <= 0.0:
            return
        r = self.rect()
        s = 1.0 + 0.06 * (1 if self.hover else 0) + self.pop
        w, h = int(r.w * s), int(r.h * s)
        r = pygame.Rect(int(self.cx - w / 2), int(self.cy - h / 2), w, h)
        # vẽ vào buffer để fade được cả nút + quầng
        buf = pygame.Surface((r.w + 80, r.h + 80), pygame.SRCALPHA)
        lr = pygame.Rect(40, 40, r.w, r.h)
        if self.hover or self.pop > 0.01:
            for i in range(4, 0, -1):
                rr = lr.inflate(i * 9, i * 9)
                pygame.draw.rect(buf, mix(glow_col, (0, 0, 0), 0.45),
                                 rr, 2, border_radius=rr.h // 2)
        # thân viên pin
        pygame.draw.rect(buf, mix(edge, (20, 8, 16), 0.35),
                         lr.inflate(8, 8), border_radius=lr.h // 2 + 4)
        pygame.draw.rect(buf, fill, lr, border_radius=lr.h // 2)
        pygame.draw.rect(buf, mix(fill, (255, 255, 255), 0.5),
                         (lr.x + 4, lr.y + 4, lr.w - 8, lr.h // 2 - 4),
                         border_radius=lr.h // 2)
        pygame.draw.rect(buf, mix(fill, (255, 255, 255), 0.12),
                         (lr.x + 4, lr.y + lr.h // 2, lr.w - 8, lr.h // 2 - 4),
                         border_radius=lr.h // 2)
        font = _fontc(max(22, int(28 * lr.h / 56)))
        txt = font.render(self.label, True, (255, 255, 255))
        sh = font.render(self.label, True, mix(edge, (40, 10, 30), 0.6))
        sr = txt.get_rect(center=(lr.centerx, lr.centery - 1))
        buf.blit(sh, sr.move(0, 2))
        buf.blit(txt, sr)
        if self.fade < 1.0:
            buf.set_alpha(int(255 * min(1.0, self.fade)))
        surf.blit(buf, (r.x - 40, r.y - 40))


_FONTCACHE = {}


def _fontc(size, bold=True):
    k = (int(size), bold)
    f = _FONTCACHE.get(k)
    if f is None:
        f = load_font(size, bold)
        _FONTCACHE[k] = f
    return f


# ============================== GAME ==============================
WALK, AIM, SAD, HIT, OPEN, ASK, FINALE = range(7)
THANKS = 7                     # sau khi bấm YES: thư khép + thư cảm ơn + mưa tim + nổ


class Game:
    def __init__(self):
        pygame.init()
        pygame.mouse.set_visible(False)
        pygame.display.set_caption("SQUIRREL VALENTINE - yes/no nhe?")
        try:
            self.screen = pygame.display.set_mode((W, H), pygame.SCALED)
        except pygame.error:
            self.screen = pygame.display.set_mode((W, H))
        self.canvas = pygame.Surface((W, H)).convert()
        self.clock = pygame.time.Clock()

        self.th_i = 0
        self.th = THEMES[0]
        self.bg = make_background(self.th)
        self.ground = make_ground(self.th)

        self.t = 0.0
        self.phase = WALK
        self.squirrel = Squirrel()
        self.letter = Letter(LX, LY)
        self.letter.text_surf = self.build_paper()

        self.shot = None
        self.shot_num = 0
        self.aim_stage = 0
        self.aim_t = 0.0
        self.arrow = None
        self.stuck = []
        self.sad_t = 0.0
        self.hint_t = 0.0

        self.sparks = []
        self.rings = []
        self.burst = []
        self.petals = []
        self.ambient = []

        # hai nút đối xứng quanh tâm màn hình: YES phải, NO trái
        self.yes = Button(660, 540, "YES", 132, 58)
        self.no = Button(340, 540, "NO", 118, 58)
        self.no_presses = 0
        self.no_gone = False
        self.ask_t = 0.0
        self.blink_t = 2.0
        self.giggle_t = 0.0

        self.finale_t = 0.0
        self.burst_armed = 2
        self.last_fire = 0.0
        self.f_arrow = None
        self.burst_timer = 0.0
        self.petal_timer = 0.0
        self.ilove = self.build_ilove()
        self.ilove_fade = 0.0
        self.thanks_t = 0.0
        self.thanks_letter = None
        self.heart_rain_t = 0.0
        self.firework_t = 0.0

        self.mouse = (W // 2, H // 2)
        self.show_help = False
        self._help_imgs = None

    # -------------------- TEXTE / GIẤY THƯ --------------------
    def build_paper(self):
        f1 = load_font(24)
        f2 = load_font(20)
        l1 = f1.render("Will you be", True, (154, 56, 92))
        l2 = f2.render("my Valentine?", True, (186, 96, 126))
        w, h = 200, 124
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 250, 241, 255), (0, 0, w, h),
                         border_radius=10)
        pygame.draw.rect(s, (226, 206, 187, 255), (0, 0, w, h),
                         2, border_radius=10)
        s.blit(l1, l1.get_rect(center=(w // 2, 31)))
        draw_heart(s, w // 2, 60, 7, (242, 92, 128))
        s.blit(l2, l2.get_rect(center=(w // 2, 82)))
        return s

    def build_thanks(self):
        f1 = load_font(22)
        f2 = load_font(19)
        l1 = f1.render("Thank you", True, (130, 40, 70))
        l2 = f2.render("for saying yes!", True, (160, 70, 100))
        w, h = 224, 104
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(s, (255, 252, 246, 255), (0, 0, w, h),
                         border_radius=10)
        pygame.draw.rect(s, (232, 198, 166, 255), (0, 0, w, h),
                         2, border_radius=10)
        s.blit(l1, l1.get_rect(center=(w // 2, 24)))
        draw_heart(s, w // 2, 54, 8, (250, 80, 120))
        s.blit(l2, l2.get_rect(center=(w // 2, 84)))
        return s

    def build_ilove(self):
        f = load_font(84)
        txt = f.render("I LOVE YOU", True, (255, 244, 248))
        pad = 46
        w_, h_ = txt.get_width() + pad * 2, txt.get_height() + pad * 2
        s = pygame.Surface((w_, h_), pygame.SRCALPHA)
        # quầng sáng mềm nhiều lớp
        for i in range(5):
            c = mix((255, 120, 170), (0, 0, 0), 0.62)
            t2 = f.render("I LOVE YOU", True, c)
            g = pygame.Surface((w_, h_), pygame.SRCALPHA)
            g.blit(t2, t2.get_rect(center=(w_ / 2, h_ / 2)))
            g = pygame.transform.smoothscale(g, (w_ // 4, h_ // 4))
            g = pygame.transform.smoothscale(g, (w_, h_))
            s.blit(g, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        # trái tim hai bên + ở giữa
        draw_heart(s, pad + 40, h_ - 26, 24, (255, 92, 140))
        draw_heart(s, w_ - pad - 40, h_ - 26, 24, (255, 92, 140))
        draw_heart(s, w_ // 2 - 3, h_ - 22, 18, (255, 150, 185))
        draw_heart(s, w_ // 2 - 3, h_ - 22, 9, (255, 240, 248))
        s.blit(txt, txt.get_rect(center=(w_ / 2, h_ / 2 - 4)))
        return s

    # -------------------- ĐỔI MÀU --------------------
    def press_r(self):
        self.th_i = (self.th_i + 1) % len(THEMES)
        self.th = THEMES[self.th_i]
        self.bg = make_background(self.th)
        self.ground = make_ground(self.th)

    # -------------------- VẬT LÝ CÚ BẮN --------------------
    def make_shot(self, win):
        """Vật lý ném xiên qua Nguyên điểm tay cung: mũi tên đáp ĐÚNG (tx,ty)
        trong đúng T giây (giải lặp theo lệch 40px đầu dây khi rời tay).
        - Phát 1: lượn VƯỢT qua bức thư (cả quỹ đạo luôn cao hơn miệng thư),
          đáp xuống bãi cỏ xa bên phải -> trượt rõ.
        - Phát 2: cắm xuống bãi cỏ TRƯỚC bức thư -> trượt rõ.
        - Phát 3 (win): trúng ngay con dấu ở TÂM thư -> mở thư."""
        gx, gy = BOW_ORIGIN
        T = 1.05
        if win:
            tx, ty = LX, LY                   # trúng tâm thư (con dấu) -> mở thư
        elif self.shot_num == 0:
            tx, ty, T = 1010, GROUND - 6, 3.10  # vọt cao qua thư, đáp sát mép phải
        else:
            tx, ty, T = 300, GROUND - 6, 0.9  # cắm cỏ phía trước thư
        vx = (tx - gx) / T
        vy = (ty - gy - 0.5 * G_FORCE * T * T) / T
        ux = math.cos(math.atan2(vy, vx)); uy = math.sin(math.atan2(vy, vx))
        for _ in range(3):
            vx = (tx - gx - ux * 40.0) / T
            vy = (ty - gy - uy * 40.0 - 0.5 * G_FORCE * T * T) / T
            ang = math.atan2(vy, vx)
            ux, uy = math.cos(ang), math.sin(ang)
        return dict(tx=tx, ty=ty, T=T, vx=vx, vy=vy, ang=ang, win=win,
                    ox=ux * 40.0, oy=uy * 40.0)

    def _bow_geom(self, pull):
        gx, gy = BOW_ORIGIN
        ang = self.shot["ang"]
        geom = bow_geometry(gx, gy, ang, pull)
        # tay trước giữ GRIP (giữa thân cung), tay sau kéo dây ở nock
        self.squirrel.aim = (geom[5], geom[2], geom[3][0], geom[3][1])
        return geom

    def begin_shot(self, win):
        self.shot = self.make_shot(win)
        self.shot_num += 1
        self.aim_stage = 0
        self.aim_t = 0.0
        self.arrow = None
        self.phase = AIM
        self.squirrel.pose = "aim"
        self.squirrel.expr = "concentrate"
        self.squirrel.ear_droop = 0.0

    def _fire(self):
        gx, gy = BOW_ORIGIN
        if self.shot["win"]:
            self.squirrel.expr = "happy"
        self.arrow = dict(tt=0.0, T=self.shot["T"], vx=self.shot["vx"],
                          vy=self.shot["vy"], win=self.shot["win"],
                          ang=self.shot["ang"], ox=self.shot["ox"],
                          oy=self.shot["oy"])
        self.squirrel.pull = 0.0

    def _resolve_arrow(self):
        if self.arrow is None:
            return
        a = self.arrow
        gx, gy = BOW_ORIGIN
        tt = a["tt"]
        bx, by = gx + a["ox"], gy + a["oy"]
        tipx, tipy = bx + a["vx"] * tt, by + a["vy"] * tt + 0.5 * G_FORCE * tt * tt
        vy = a["vy"] + G_FORCE * tt
        if a["win"] and tt >= a["T"]:
            self.arrow = None
            self.letter.hit_letter()
            self.stuck.append((tipx, tipy, math.atan2(vy, a["vx"]), True))
            for _ in range(10):
                self.sparks.append(dict(
                    x=tipx, y=tipy, vx=random.uniform(-160, 160),
                    vy=random.uniform(-260, 40), tt=0.0,
                    life=random.uniform(0.4, 0.8),
                    col=self.th["glow"], sz=3))
            self.phase = HIT
            self.squirrel.expr = "happy"
            return
        if not a["win"] and tt >= a["T"]:
            # vẫn TRÚNG bức thư (nhưng chưa trúng con dấu) -> thư giật mình
            hw, hh = ENV_W / 2.0 + 6, ENV_H / 2.0 + 6
            on_letter = (self.letter.x - hw <= tipx <= self.letter.x + hw and
                         self.letter.y - hh <= tipy <= self.letter.y + hh)
            if on_letter:
                self.arrow = None
                self.letter.hit_letter()
                self.stuck.append((tipx, tipy, math.atan2(vy, a["vx"]), True))
                self.puff(tipx, tipy)
                self.phase = SAD
                self.sad_t = 1.15
                self.squirrel.pose = "sad"
                self.squirrel.expr = "sad"
                self.squirrel.ear_droop = 1.0
                return
        if not a["win"] and (tipy >= GROUND - 12):
            self.arrow = None
            self.stuck.append((tipx, GROUND - 8, math.atan2(vy, a["vx"]), False))
            self.puff(tipx, GROUND - 10)
            self.phase = SAD
            self.sad_t = 1.15
            self.squirrel.pose = "sad"
            self.squirrel.expr = "sad"
            self.squirrel.ear_droop = 1.0
            return

    def puff(self, x, y):
        for _ in range(9):
            self.sparks.append(dict(x=x, y=y, vx=random.uniform(-60, 60),
                                    vy=random.uniform(-150, -20), tt=0.0,
                                    life=random.uniform(0.5, 0.9),
                                    col=(214, 182, 150), sz=3))

    # -------------------- UPDATE --------------------
    def update(self, dt):
        self.t += dt
        self.squirrel.blink = 0.0

        if self.phase in (WALK, AIM, SAD, HIT, OPEN, ASK, THANKS, FINALE):
            self.update_particles(dt)
            self.letter.update(dt)
            for a in self.ambient:
                a["x"] += a["v"] * dt
                if a["x"] > W + 30:
                    a["x"] = -30

        if self.phase == WALK:
            sp = 98.0
            if self.squirrel.x < STOP_X - 6:
                self.squirrel.x += sp * dt
                self.squirrel.pose = "walk"
                self.squirrel.walk_ph += dt * 11.0
                self.squirrel.bob = math.sin(self.squirrel.walk_ph) * 2.2
            else:
                self.squirrel.x = STOP_X - 6
                self.squirrel.pose = "idle"
                self.squirrel.bob = 0.0
                self.squirrel.walk_ph = 0.0
                self.begin_shot(win=False)
        elif self.phase == AIM:
            self.advance_aim(dt)
            if self.arrow is not None:
                a = self.arrow
                a["tt"] += dt
                if a["win"] and a["tt"] >= a["T"]:
                    self._resolve_arrow()
                elif not a["win"]:
                    gx, gy = BOW_ORIGIN
                    by = gy + a["oy"]
                    tipy = by + a["vy"] * a["tt"] + 0.5 * G_FORCE * a["tt"] ** 2
                    vy = a["vy"] + G_FORCE * a["tt"]
                    if a["tt"] >= a["T"] or (tipy >= GROUND - 12 and vy > 0) \
                            or a["tt"] > a["T"] + 1.0:
                        self._resolve_arrow()
        elif self.phase == SAD:
            self.sad_t -= dt
            self.squirrel.ear_droop = min(1.0, self.squirrel.ear_droop + dt * 8)
            if self.sad_t <= 0:
                win = self.shot_num >= 2
                self.begin_shot(win=win)
        elif self.phase == HIT:
            if self.letter.wob <= 0:
                self.phase = OPEN
                self.squirrel.pose = "idle"
                self.squirrel.expr = "happy"
        elif self.phase == OPEN:
            if self.letter.open:
                self.phase = ASK
                self.ask_t = 0.0
                self.squirrel.expr = "giggle"
                self.giggle_t = 1.2
        elif self.phase == ASK:
            self.update_ask(dt)
        elif self.phase == THANKS:
            self.update_thanks(dt)
        elif self.phase == FINALE:
            self.update_finale(dt)

        # blink ngẫu nhiên
        self.blink_t -= dt
        if self.blink_t <= 0:
            self.squirrel.blink = 0.55
            self.blink_t = random.uniform(2.0, 4.2)
        if self.giggle_t > 0:
            self.giggle_t -= dt
        else:
            self.squirrel.expr = "happy"

    def advance_aim(self, dt):
        self.aim_t += dt
        pull = 0.0
        st = self.aim_stage
        if st == 0:                       # nhấc cung lên
            if self.aim_t >= 0.35:
                self.aim_stage, self.aim_t = 1, 0.0
        elif st == 1:                     # kéo dây (vật lý: ease pull 0->1)
            pull = ease_inout(min(1.0, self.aim_t / 0.95))
            if self.aim_t >= 0.95:
                pull = 1.0
                self.aim_stage, self.aim_t = 2, 0.0
        elif st == 2:                     # giữ nhịp, khẽ run
            pull = 1.0
            if self.aim_t >= 0.22:
                self._fire()
                self.aim_stage, self.aim_t = 3, 0.0
        elif st == 3:                     # hồi cung (giật tới)
            pass
        self.squirrel.pull = pull
        if self.shot is not None:
            self._bow_geom(pull)

    def update_ask(self, dt):
        self.ask_t = min(1.0, self.ask_t + dt * 2.0)
        self.yes.update(dt)
        if not self.no_gone:
            self.no.update(dt)
        if self.squirrel.pose != "idle":
            self.squirrel.pose = "idle"

    def no_click(self):
        if self.no_gone:
            return
        self.no_presses += 1
        if self.no_presses >= MAX_NO_DODGES:
            self.no_gone = True
            self.no.visible = False
            self.no_poof()
        else:
            for _ in range(8):
                x = random.uniform(250, 860)
                y = random.uniform(440, 620)
                if abs(x - self.yes.cx) > 230 and abs(x - self.mouse[0]) > 150:
                    break
            self.no.target = (x, y)
            self.no.pop = 0.25
        self.yes.scale *= 1.22
        self.no.scale *= 0.86
        self.giggle_t = 0.9
        self.squirrel.expr = "giggle"

    def no_poof(self):
        x, y = self.no.cx, self.no.cy
        for _ in range(14):
            self.burst.append(dict(
                x=x, y=y, vx=random.uniform(-180, 180),
                vy=random.uniform(-260, -40), tt=0.0, life=0.9,
                rot=random.uniform(0, 6.28), vrot=random.uniform(-8, 8),
                sz=random.uniform(4, 8),
                col=mix(self.th["heart"], (255, 255, 255), 0.15)))

    def yes_click(self):
        self.phase = THANKS
        self.thanks_t = 0.0
        self.heart_rain_t = 0.0
        self.firework_t = 0.0
        self.f_arrow = None
        self.burst_timer = 0.4
        self.petal_timer = 0.0
        self.ilove_fade = 0.0
        self.squirrel.pose = "idle"
        self.squirrel.expr = "happy"
        self.squirrel.ear_droop = 0.0

        # khép bức thư tình lại + chuẩn bị bức thư cảm ơn (bung ra sau)
        self.letter.begin_close()
        self.thanks_letter = Letter(LX, LY)
        self.thanks_letter.text_surf = self.build_thanks()
        self.thanks_letter.begin_open()
        self.thanks_letter.begin_pop()
        self.thanks_letter.pop = 0.0  # bật pop mạnh ngay

        # nổ RỀN ngay khi bấm YES
        for _ in range(6):
            self.burst_hearts(random.uniform(140, W - 140),
                              random.uniform(80, 320),
                              random.randint(22, 40))
        for _ in range(14):
            self.spawn_heart_rain()

    def update_finale(self, dt):
        self.finale_t += dt
        if self.burst_armed == 2 and self.finale_t > 0.12:
            self.burst_armed = 1
            self.burst_hearts(W // 2, H // 2 + 6, 44)
        elif self.burst_armed == 1 and self.finale_t > 0.55:
            self.burst_armed = 0
            self.burst_hearts(W // 2, H // 2 + 6, 32)
        if self.finale_t > 0.4 and self.ilove_fade < 1.0:
            self.ilove_fade = min(1.0, self.ilove_fade + dt * 0.8)
        if self.f_arrow is None and self.finale_t > 1.2 and self.finale_t - self.last_fire > 2.0:
            self.spawn_f_arrow()
        if self.f_arrow is not None:
            a = self.f_arrow
            a["tt"] += dt
            gx, gy = BOW_ORIGIN[0] + 20, BOW_ORIGIN[1]
            vy = a["vy"] + G_FORCE * a["tt"]
            if vy >= 0:
                tipx = gx + a["vx"] * a["tt"]
                tipy = gy + a["vy"] * a["tt"] + 0.5 * G_FORCE * a["tt"] ** 2
                self.burst_hearts(tipx, tipy, 34)
                self.rings.append(dict(x=tipx, y=tipy, tt=0.0, life=0.7,
                                       col=self.th["glow"]))
                self.f_arrow = None
                self.last_fire = self.finale_t
        self.petal_timer -= dt
        if self.petal_timer <= 0:
            self.petal_timer = 0.4
            h = self.th["heart"]
            picks = [h, mix(h, (255, 255, 255), 0.2), mix(h, (0, 0, 0), 0.25)]
            for _ in range(2):
                self.petals.append(dict(
                    x=random.uniform(0, W), y=-20,
                    vy=random.uniform(46, 90), sway=random.uniform(0, 6.28),
                    tt=0.0, life=random.uniform(4, 6),
                    rot=random.uniform(0, 6.28), vrot=random.uniform(-2, 2),
                    sz=random.uniform(7, 12), col=random.choice(picks)))

    def update_thanks(self, dt):
        self.thanks_t += dt
        if self.thanks_t >= 1.15 and self.thanks_letter is not None:
            self.thanks_letter.update(dt)

        # mưa tim rơi từ trên xuống
        self.heart_rain_t -= dt
        if self.heart_rain_t <= 0:
            self.heart_rain_t = 0.07
            self.spawn_heart_rain()
        # cái nổ rải rác liên tục
        self.firework_t -= dt
        if self.firework_t <= 0:
            self.firework_t = random.uniform(0.22, 0.6)
            self.burst_hearts(random.uniform(70, W - 70),
                              random.uniform(50, 250),
                              random.randint(18, 34))
        # xong màn cảm ơn -> đốt pháo hoa lâu dài
        if self.thanks_t > 6.5:
            self.phase = FINALE
            self.finale_t = 0.0
            self.burst_armed = 2
            self.f_arrow = None
            self.burst_timer = 0.0
            self.petal_timer = 0.0
            self.last_fire = 0.0
            self.ilove_fade = 0.0

    def spawn_heart_rain(self):
        h = self.th["heart"]
        picks = [h, mix(h, (255, 255, 255), 0.2), mix(h, (0, 0, 0), 0.25)]
        for _ in range(3):
            self.petals.append(dict(
                x=random.uniform(0, W), y=-26,
                vy=random.uniform(130, 280), sway=random.uniform(0, 6.28),
                tt=0.0, life=random.uniform(3.0, 6.0),
                rot=random.uniform(0, 6.28), vrot=random.uniform(-3.5, 3.5),
                sz=random.uniform(7, 14), col=random.choice(picks)))

    def spawn_f_arrow(self):
        gx, gy = BOW_ORIGIN[0] + 20, BOW_ORIGIN[1]
        tx = random.uniform(380, 760)
        ty = random.uniform(110, 210)
        T = 1.05
        vx = (tx - gx) / T
        vy = (ty - gy - 0.5 * G_FORCE * T * T) / T
        self.f_arrow = dict(tt=0.0, vx=vx, vy=vy, tx=tx, ty=ty)
        self.last_fire = self.finale_t

    def burst_hearts(self, x, y, n):
        h, glow = self.th["heart"], self.th["glow"]
        picks = [h, mix(h, (255, 255, 255), 0.18), mix(h, (0, 0, 0), 0.22),
                 glow]
        for _ in range(n):
            a = random.uniform(0, math.tau)
            sp = random.uniform(90, 380)
            self.burst.append(dict(
                x=x, y=y, vx=math.cos(a) * sp, vy=math.sin(a) * sp,
                tt=0.0, life=random.uniform(1.1, 1.8),
                rot=random.uniform(0, 6.28), vrot=random.uniform(-6, 6),
                sz=random.uniform(5, 12), col=random.choice(picks)))
        self.rings.append(dict(x=x, y=y, tt=0.0, life=0.7, col=self.th["glow"]))

    def update_particles(self, dt):
        for p in self.sparks:
            p["tt"] += dt
            p["vy"] += 300 * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
        self.sparks = [p for p in self.sparks if p["tt"] < p["life"]]
        for p in self.burst:
            p["tt"] += dt
            p["vy"] += 420 * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["rot"] += p["vrot"] * dt
        self.burst = [p for p in self.burst if p["tt"] < p["life"]]
        for r in self.rings:
            r["tt"] += dt
        self.rings = [r for r in self.rings if r["tt"] < r["life"]]
        for p in self.petals:
            p["tt"] += dt
            p["x"] += 24 * math.sin(p["tt"] * 2 + p["sway"]) * dt
            p["y"] += p["vy"] * dt
            p["rot"] += p["vrot"] * dt
        self.petals = [p for p in self.petals if p["tt"] < p["life"]]

    # -------------------- VẼ --------------------
    def draw_particles(self, surf):
        for p in self.sparks:
            k = 1 - p["tt"] / p["life"]
            col = mix(p["col"], (0, 0, 0), 1 - k)
            r = max(1, int(p["sz"] * k))
            pygame.draw.circle(surf, mix(col, (0, 0, 0), 0.6),
                               (int(p["x"]) + 1, int(p["y"]) + 1), r + 2)
            pygame.draw.circle(surf, col, (int(p["x"]), int(p["y"])), r)
        for p in self.burst:
            k = 1 - p["tt"] / p["life"]
            c = mix(p["col"], (0, 0, 0), 1 - k)
            s = p["sz"] * (0.5 + 0.5 * k)
            draw_heart(surf, p["x"], p["y"], s + 2, mix(c, (0, 0, 0), 0.55),
                       rot=p["rot"], pts=12)
            draw_heart(surf, p["x"], p["y"], s, c, rot=p["rot"], pts=12)
        for r in self.rings:
            k = r["tt"] / r["life"]
            rad = int(20 + 130 * k)
            c = mix(r["col"], (0, 0, 0), 1 - k)
            c2 = mix(c, (255, 255, 255), 0.3)
            pygame.draw.circle(surf, c, (int(r["x"]), int(r["y"])),
                               rad, max(2, int(5 * (1 - k))))
            pygame.draw.circle(surf, c2, (int(r["x"]), int(r["y"])),
                               int(rad * 0.66), max(1, int(3 * (1 - k))))
        for p in self.petals:
            k = 1 - p["tt"] / p["life"]
            draw_heart(surf, p["x"], p["y"], p["sz"],
                       mix(p["col"], (0, 0, 0), 0.6 * (1 - k)),
                       rot=p["rot"], pts=12)

    def draw(self):
        surf = self.canvas
        th = self.th
        surf.blit(self.bg, (0, 0))
        surf.blit(self.ground, (0, 0))

        # tên cắm đất
        for sx, sy, ang, on_letter in self.stuck:
            if not on_letter:
                draw_arrow(surf, sx + 20, sy, ang, len_=70)

        self.letter.draw(surf, th)

        # sau khi bấm YES: bức thư "Cảm ơn" bung ra đè lên thư cũ đã khép
        if self.phase in (THANKS, FINALE) and self.thanks_t >= 1.15 \
                and self.thanks_letter is not None:
            self.thanks_letter.draw(surf, th)

        # tên cắm vào thư (vẽ TRƯỚC thư? không - vẽ SAU để nổi trên mặt thư)
        for sx, sy, ang, on_letter in self.stuck:
            if on_letter:
                draw_arrow(surf, sx, sy, ang, len_=70)

        # sóc (đuôi vẽ trong draw; cung/mũi tên vẽ sau)
        self.squirrel.draw(surf, self.t)

        if self.phase == AIM and self.shot is not None:
            pull = self.squirrel.pull
            geom = self._bow_geom(pull)
            draw_bow(surf, geom)
            # bàn tay trước nắm grip — vẽ CHỒNG LÊN thân cung
            gx, gy = geom[5]
            pygame.draw.circle(surf, Squirrel.SKIN, (int(gx), int(gy)), 6)
            pygame.draw.circle(surf, mix(Squirrel.SKIN, (255, 255, 255), 0.35),
                               (int(gx), int(gy)), 3)
            if self.arrow is None and self.aim_stage < 3:
                nock = geom[2]; ux, uy = geom[3]
                tipx = nock[0] + ux * ARROW_LEN
                tipy = nock[1] + uy * ARROW_LEN
                draw_arrow(surf, tipx, tipy, self.shot["ang"])
        elif self.phase == FINALE and self.f_arrow is not None:
            gx, gy = BOW_ORIGIN[0] + 20, BOW_ORIGIN[1]
            a = self.f_arrow
            tipx = gx + a["vx"] * a["tt"]
            tipy = gy + a["vy"] * a["tt"] + 0.5 * G_FORCE * a["tt"] ** 2
            ang = math.atan2(a["vy"] + G_FORCE * a["tt"], a["vx"])
            draw_arrow(surf, tipx, tipy, ang, len_=90)

        # mũi tên bay
        if self.arrow is not None:
            gx, gy = BOW_ORIGIN
            a = self.arrow
            bx, by = gx + a["ox"], gy + a["oy"]
            tipx = bx + a["vx"] * a["tt"]
            tipy = by + a["vy"] * a["tt"] + 0.5 * G_FORCE * a["tt"] ** 2
            ang = math.atan2(a["vy"] + G_FORCE * a["tt"], a["vx"])
            draw_arrow(surf, tipx, tipy, ang)

        self.draw_particles(surf)

        # finale: chữ lớn + dồn pháo hoa tim
        if self.phase == FINALE:
            if self.ilove_fade > 0.01:
                g = self.ilove.copy()
                g.set_alpha(int(255 * self.ilove_fade))
                surf.blit(g, g.get_rect(center=(W // 2, 96)))

        # nút YES / NO (chỉ hiện khi thư đã mở bày chữ, rồi mới fade vào)
        if self.phase == ASK:
            app = clamp((self.ask_t - 0.30) / 0.3, 0.0, 1.0)
            self.yes.fade = app
            if not self.no_gone:
                self.no.fade = app
            if app > 0.0:
                self.yes.draw(surf, mix(th["heart"], (255, 255, 255), 0.15),
                              mix(th["heart"], (40, 8, 28), 0.45), th["glow"])
                if not self.no_gone:
                    self.no.draw(surf, (216, 128, 148), (132, 74, 92), th["glow"])

        # con trỏ = trái tim
        mx, my = self.mouse
        ph = self.phase
        draw_heart(surf, mx, my, 10 + math.sin(self.t * 6) * 1.2, th["heart"])

        if self.show_help:
            if self._help_imgs is None or getattr(self, "_help_ti", -1) != self.th_i:
                f = _fontc(19)
                txt = "SPACE: tua nhanh     R: doi mau     H: an/ho"
                self._help_text = (f.render(txt, True, th["text"]),
                                   f.render(txt, True, mix((0, 0, 0), th["ground_dark"], 0.5)))
                self._help_imgs = True
                self._help_ti = self.th_i
            txt, sh = self._help_text
            pos = (W // 2 - txt.get_width() // 2, H - 28)
            surf.blit(sh, (pos[0] + 1, pos[1] + 1))
            surf.blit(txt, pos)

    # -------------------- INPUT + VÒNG LẶP --------------------
    def skip(self):
        if self.phase in (WALK, SAD, AIM):
            self.arrow = None
            self.letter.hit_letter()
            self.phase = OPEN
            self.letter.open_t = 1.0
            self.letter.reveal = 1.0
            self.squirrel.expr = "happy"
        elif self.phase == HIT:
            self.phase = OPEN
        elif self.phase == OPEN:
            self.letter.open_t = 1.0
            self.letter.reveal = 1.0
        elif self.phase == ASK:
            self.yes_click()
        elif self.phase == THANKS:
            self.thanks_t = 99.0

    def run(self):
        while True:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_ESCAPE, pygame.K_q):
                        pygame.quit()
                        sys.exit()
                    elif e.key == pygame.K_r:
                        self.press_r()
                    elif e.key == pygame.K_SPACE:
                        self.skip()
                    elif e.key == pygame.K_h:
                        self.show_help = not self.show_help
                if e.type == pygame.MOUSEMOTION:
                    self.mouse = e.pos
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    if self.phase == ASK and self.ask_t >= 0.30:
                        if self.yes.rect().collidepoint(e.pos):
                            self.yes_click()
                        elif (not self.no_gone) and self.no.rect().collidepoint(e.pos):
                            self.no_click()
            self.yes.hover = self.phase == ASK and self.ask_t >= 0.30 and \
                self.yes.rect().collidepoint(self.mouse)
            self.no.hover = self.phase == ASK and self.ask_t >= 0.30 and \
                not self.no_gone and self.no.rect().collidepoint(self.mouse)
            self.update(dt)
            self.draw()
            self.screen.blit(self.canvas, (0, 0))
            pygame.display.flip()


if __name__ == "__main__":
    Game().run()