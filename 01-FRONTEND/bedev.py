import pygame
import math
import random
import re
import sys

pygame.init()
WIDTH, HEIGHT = 760, 960
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rose Born From Light - Cosmic Stippling 🌹✨")
clock = pygame.time.Clock()

# --- BẢNG MÀU CHÍNH (kế thừa từ bản vẽ gốc) ---
SPACE_BG = (6, 5, 14)

# Cánh hoa
OUTLINE_ROSE  = (255, 230, 240)  # Viền hạt sáng nổi bật
PETAL_BASE    = (255, 77, 128)   # Màu hồng đào tươi

# Cành và lá
OUTLINE_GREEN = (180, 255, 120)  # Viền lá sáng
LEAF_BASE     = (118, 215, 47)   # Màu xanh mạ tươi

# Phụ kiện
STAR_GOLD     = (255, 215, 30)   # Ngôi sao 4 cánh bên phải
HEART_PINK    = (255, 95, 145)   # Trái tim nhỏ bên trái
TEXT_LILAC    = (196, 184, 232)  # Chữ ký "Tờ coder" cuối tranh

# -------------------------------------------------------------
# 1. HÌNH HỌC: NẠP TRỰC TIẾP FILE SVG HOA HỒNG (bản vẽ gốc)
#    Toàn bộ hạt chấm được rải theo đúng đường nét của bản vẽ SVG:
#    thân cành, gai, 2 lá có gân, đài hoa, đóa hồng xoáy, trái tim và
#    ngôi sao. Đường nét SVG được làm phẳng thành polyline rồi lấy mẫu
#    điểm để rải hạt như trước. Chữ ký cũ trong SVG đã bỏ, thay bằng
#    chữ ký "Tờ coder" (rải hạt theo nét chữ từ font).
# -------------------------------------------------------------
SVG_SRC = r'''<?xml version="1.0" standalone="no"?>
<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 20010904//EN"
 "http://www.w3.org/TR/2001/REC-SVG-20010904/DTD/svg10.dtd">
<svg version="1.0" xmlns="http://www.w3.org/2000/svg"
 width="736.000000pt" height="736.000000pt" viewBox="0 0 736.000000 736.000000"
 preserveAspectRatio="xMidYMid meet">

<g transform="translate(0.000000,736.000000) scale(0.100000,-0.100000)"
fill="#000000" stroke="none">
<path d="M3713 6531 c-64 -18 -171 -65 -229 -101 -16 -10 -30 -9 -74 5 -37 12
-103 19 -200 22 -128 5 -157 3 -235 -17 -165 -40 -313 -128 -392 -232 -78
-102 -103 -171 -112 -306 l-6 -104 -71 -22 c-269 -86 -446 -340 -406 -584 21
-128 118 -273 235 -352 48 -32 62 -71 98 -254 33 -171 57 -252 107 -351 123
-248 324 -420 607 -519 18 -7 18 -8 -6 -24 -14 -9 -73 -59 -132 -111 -94 -82
-107 -97 -107 -126 0 -18 8 -38 18 -47 20 -17 218 -48 310 -48 84 0 202 25
278 60 l62 28 7 -67 c8 -79 34 -149 71 -198 27 -35 27 -36 20 -151 -3 -64 -8
-118 -11 -120 -3 -3 -28 -13 -57 -23 -30 -10 -61 -28 -72 -43 -33 -43 -3 -82
127 -169 12 -9 21 -39 32 -107 8 -52 26 -151 40 -219 34 -167 55 -334 55 -437
0 -96 -26 -293 -45 -339 l-12 -30 -36 72 c-37 72 -37 74 -37 196 0 447 -204
793 -579 982 -160 81 -413 135 -624 135 -212 -1 -308 -28 -330 -94 -13 -39 -4
-62 54 -141 57 -79 100 -160 184 -350 121 -276 221 -418 373 -533 157 -118
328 -186 571 -228 204 -35 247 -64 298 -204 39 -106 39 -109 -28 -237 -33 -64
-62 -135 -66 -158 -13 -99 83 -178 214 -178 79 1 125 27 157 92 59 116 131
311 175 476 l27 100 66 35 c93 49 110 66 106 109 -3 33 -9 39 -68 71 l-65 35
-3 63 c-3 54 1 70 29 123 59 110 113 138 302 159 164 17 270 47 397 110 190
95 337 243 434 437 50 99 79 180 131 370 43 155 85 258 150 373 72 128 -16
186 -245 160 -422 -48 -801 -242 -997 -511 -135 -184 -231 -468 -234 -689 0
-36 -4 -73 -7 -82 -9 -21 -85 298 -109 452 -20 132 -22 412 -4 540 15 105 47
240 60 253 4 4 36 -1 69 -12 76 -26 211 -28 309 -5 46 11 91 14 139 10 54 -4
75 -2 92 10 48 33 17 120 -72 201 l-54 50 73 52 c40 29 106 86 145 127 55 57
93 85 161 120 123 64 281 170 360 242 278 256 338 650 140 912 -23 30 -39 59
-37 65 67 148 87 228 87 355 0 121 -16 195 -64 284 -96 181 -330 306 -574 306
l-79 0 -74 76 c-113 114 -233 188 -387 240 -109 37 -322 44 -430 15z m307 -75
c41 -8 106 -25 143 -39 241 -88 470 -329 522 -549 20 -84 18 -101 -4 -56 -11
21 -17 46 -15 55 3 11 -12 40 -36 71 -22 29 -40 54 -40 57 0 2 -11 21 -25 41
-14 20 -22 40 -19 45 3 5 1 8 -4 7 -5 -2 -32 23 -62 55 -29 32 -61 62 -72 68
-18 10 -18 9 -3 -27 8 -20 15 -38 15 -40 0 -2 7 -4 15 -4 18 0 19 -9 1 -32
-20 -27 -36 -22 -43 13 -3 17 -13 33 -22 36 -29 11 -39 23 -34 43 3 11 14 20
24 20 25 0 24 8 -3 32 -45 39 -144 90 -233 121 -79 27 -103 31 -205 31 -134 1
-210 -19 -326 -83 -77 -43 -206 -162 -249 -228 -16 -26 -35 -43 -46 -43 -11 0
-19 -2 -19 -4 0 -2 -3 -12 -7 -22 -4 -11 -3 -15 5 -10 23 14 21 -13 -3 -38
-22 -24 -25 -25 -25 -8 0 10 9 44 19 74 60 175 225 326 429 392 110 37 205 43
322 22z m-677 -98 c26 -5 45 -14 41 -19 -3 -5 -10 -6 -16 -3 -6 4 -8 2 -5 -3
4 -6 0 -16 -8 -23 -12 -10 -18 -10 -32 1 -14 12 -15 12 -9 1 7 -11 4 -12 -12
-3 -30 16 -150 14 -240 -5 -94 -19 -166 -54 -210 -102 -44 -49 -91 -152 -98
-216 -5 -39 -10 -53 -23 -53 -9 0 -19 4 -22 9 -3 5 -9 2 -12 -7 -5 -10 -3 -14
5 -9 7 5 8 3 4 -5 -5 -7 -13 -10 -20 -8 -7 3 -11 -9 -12 -33 -1 -31 1 -37 14
-33 10 4 13 2 8 -5 -4 -7 -2 -10 6 -7 9 4 14 -3 16 -20 2 -31 23 -72 70 -139
64 -91 76 -106 86 -106 6 0 35 -29 65 -64 29 -35 105 -111 168 -167 154 -140
249 -249 317 -363 48 -79 45 -89 -7 -27 -23 27 -61 64 -82 82 -63 50 -222 151
-320 204 -295 157 -444 348 -462 590 -11 150 31 260 137 365 94 93 226 156
375 179 66 11 204 5 278 -11z m906 -111 c96 -48 92 -60 -15 -53 -105 6 -90 2
-98 22 -7 19 19 64 37 64 6 0 41 -15 76 -33z m-258 -158 c112 -32 198 -104
234 -194 l16 -40 -21 24 c-11 13 -24 29 -28 36 -14 23 -144 115 -170 121 -15
3 -49 13 -76 21 -37 12 -72 14 -135 10 -112 -8 -182 -32 -255 -87 -33 -25 -79
-60 -103 -78 l-44 -33 20 39 c31 62 124 137 204 168 121 46 231 50 358 13z
m903 -10 c170 -57 305 -198 331 -345 l7 -39 -28 54 c-60 112 -183 222 -297
266 -25 9 -54 26 -63 36 -9 11 -21 19 -25 19 -5 0 -23 9 -41 21 l-33 21 44 -6
c24 -4 71 -16 105 -27z m-1704 -141 c0 -27 59 -137 104 -191 47 -58 60 -83 28
-54 -17 15 -18 15 -19 -3 -2 -26 57 -76 68 -58 4 7 3 19 -4 27 -12 16 29 -12
73 -49 23 -20 23 -20 2 -10 -28 14 -42 6 -35 -21 4 -12 0 -25 -8 -30 -10 -6
-10 -9 -1 -9 6 0 12 -5 12 -11 0 -6 -9 -9 -20 -6 -13 3 -18 1 -13 -6 4 -7 0
-8 -13 -4 -19 7 -19 7 0 -8 10 -8 22 -13 25 -11 3 2 12 -2 19 -10 46 -50 -116
45 -173 101 -28 28 -64 76 -79 107 -25 51 -28 67 -25 131 3 48 10 82 22 100
18 28 37 36 37 15z m1852 -55 c22 -19 23 -36 4 -52 -12 -10 -19 -8 -35 8 -42
42 -13 84 31 44z m-2285 -35 c-3 -8 -6 -5 -6 6 -1 11 2 17 5 13 3 -3 4 -12 1
-19z m1430 3 c0 -11 -5 -18 -9 -15 -4 3 -5 11 -1 19 7 21 12 19 10 -4z m-482
-66 c-22 -8 -44 -14 -50 -14 -18 1 49 28 70 28 11 0 2 -6 -20 -14z m90 5 c-27
-12 -35 -12 -35 0 0 6 12 10 28 9 24 0 25 -1 7 -9z m301 -56 c-10 -38 -91
-120 -144 -145 -60 -30 -149 -50 -175 -40 -17 7 -9 12 48 31 143 47 228 104
256 172 14 35 25 22 15 -18z m1047 -4 c26 -51 21 -218 -7 -249 -11 -12 -29
-21 -40 -19 -20 3 -21 12 -28 143 -4 94 -3 144 5 153 18 22 51 9 70 -28z
m-744 -48 c0 -58 -11 -103 -21 -86 -16 29 -18 46 -3 40 11 -4 15 2 15 26 0 30
0 31 -20 13 -11 -10 -18 -20 -15 -23 2 -3 -1 -14 -7 -26 -7 -11 -11 -24 -10
-28 1 -4 -7 -10 -18 -13 -11 -4 -20 -13 -20 -22 0 -11 -3 -13 -13 -5 -9 8 -18
4 -33 -13 -14 -16 -18 -26 -10 -29 6 -2 3 -5 -6 -5 -12 -1 -18 -9 -17 -23 0
-22 1 -22 9 -3 5 11 9 15 9 8 1 -6 3 -18 6 -26 7 -16 -23 -20 -42 -5 -8 7 -24
-2 -50 -27 -33 -32 -35 -36 -14 -30 20 6 23 4 18 -9 -4 -9 -2 -16 3 -16 5 0 7
-7 4 -15 -4 -8 -1 -15 6 -15 6 0 8 4 5 10 -4 6 1 7 12 4 16 -5 16 -4 -1 10
-11 9 -17 18 -14 21 2 3 13 -4 22 -14 17 -19 16 -21 -37 -56 -33 -22 -61 -34
-68 -29 -7 4 -10 3 -5 -4 13 -22 -138 -72 -279 -92 -44 -7 -94 -18 -112 -25
-17 -7 -34 -10 -38 -7 -4 4 -12 0 -18 -9 -14 -18 -90 -59 -109 -59 -7 0 3 14
22 30 36 30 57 39 44 18 -4 -7 -3 -8 5 -4 6 4 9 11 6 16 -6 10 72 56 270 160
268 139 384 233 483 386 15 23 30 40 35 37 4 -2 7 -30 6 -61z m-1909 18 c0 -5
-2 -10 -4 -10 -3 0 -8 5 -11 10 -3 6 -1 10 4 10 6 0 11 -4 11 -10z m-45 -10
c-11 -5 -27 -9 -35 -9 -9 0 -8 4 5 9 11 5 27 9 35 9 9 0 8 -4 -5 -9z m2792
-47 c-3 -10 -5 -2 -5 17 0 19 2 27 5 18 2 -10 2 -26 0 -35z m-2865 16 c-21
-19 -22 -46 -1 -33 5 3 7 10 4 15 -4 5 -2 9 4 9 5 0 11 -3 14 -7 2 -5 2 -3 1
4 -4 17 6 20 41 13 29 -5 28 -6 -35 -37 -71 -35 -102 -60 -139 -112 -20 -28
-22 -37 -13 -52 7 -11 8 -19 3 -19 -5 0 -11 -9 -14 -20 -3 -12 -14 -20 -26
-20 -20 0 -23 -3 -25 -32 -1 -7 -10 -16 -21 -20 -17 -5 -16 -6 6 -7 17 -1 33
-11 43 -26 9 -14 21 -23 25 -20 14 8 32 -21 25 -39 -5 -12 6 -21 45 -38 28
-13 51 -26 51 -29 0 -3 -10 -11 -22 -17 -19 -9 -20 -11 -5 -11 14 -1 17 -6 12
-21 -4 -12 -2 -20 4 -20 7 0 9 -14 5 -39 -5 -31 -2 -42 17 -62 15 -15 25 -38
26 -59 1 -29 0 -32 -10 -18 -10 14 -13 14 -30 -8 -24 -31 -19 -60 11 -57 15 2
22 -3 22 -15 0 -14 2 -14 9 -3 5 8 16 11 26 7 12 -4 16 -2 12 7 -3 8 -1 20 4
28 8 12 10 12 18 -1 7 -10 6 -17 -2 -22 -8 -5 -5 -8 8 -8 16 0 13 -4 -12 -20
-36 -21 -39 -30 -21 -48 16 -16 31 -15 22 1 -6 9 -4 9 8 -1 13 -11 16 -9 16
12 0 23 -3 24 -22 15 -20 -11 -20 -10 -4 7 10 9 37 20 60 24 26 3 42 11 40 18
-3 19 6 14 23 -12 17 -25 10 -60 -9 -49 -6 3 -7 2 -3 -3 5 -5 14 -9 20 -9 15
0 27 -71 14 -84 -6 -6 -1 -14 13 -21 19 -10 22 -9 27 9 3 11 10 18 15 15 6 -4
6 1 -1 13 -7 14 -7 23 1 31 9 9 19 5 40 -15 15 -15 28 -31 28 -35 0 -5 12 -21
26 -36 44 -46 136 -192 191 -302 56 -111 62 -130 38 -110 -8 7 -15 20 -15 30
0 10 -11 38 -25 61 -21 37 -25 40 -25 20 0 -23 -1 -24 -20 -6 -18 17 -19 41 0
30 5 -3 12 0 16 7 4 7 4 10 -1 6 -9 -8 -45 54 -45 77 0 9 -8 19 -17 22 -10 4
-22 11 -26 17 -5 6 -6 1 -2 -11 3 -12 1 -24 -4 -28 -6 -3 -9 8 -7 29 2 29 0
33 -11 24 -11 -8 -12 -7 -7 7 14 36 -45 42 -75 6 -13 -15 -13 -15 -7 2 3 10 2
16 -3 12 -7 -4 -71 49 -71 59 0 7 61 -1 67 -9 5 -4 3 -5 -4 -1 -6 3 -14 2 -17
-3 -4 -5 2 -8 11 -6 10 1 17 8 16 14 -2 6 2 11 8 11 13 0 8 42 -6 47 -6 2 -22
-7 -35 -19 -34 -32 -53 -31 -86 4 -16 17 -23 28 -16 24 18 -10 15 -1 -5 15
-11 10 -14 10 -9 2 14 -24 -5 -13 -72 40 -37 29 -80 61 -95 70 -15 10 -25 23
-21 29 5 7 2 8 -6 3 -7 -4 -15 -4 -19 1 -3 5 -25 22 -48 37 -68 46 -161 151
-191 214 -24 51 -27 69 -26 158 0 89 3 106 28 157 15 31 34 62 42 69 8 6 14
16 14 22 0 20 94 100 165 139 60 33 77 36 47 7z m1158 -116 c0 -7 -39 17 -46
28 -3 6 5 3 20 -6 14 -10 26 -19 26 -22z m825 -22 c-17 -33 -39 -52 -28 -25 5
13 3 15 -8 9 -8 -4 -11 -5 -7 0 4 4 2 15 -5 23 -10 13 -9 14 12 3 20 -11 25
-11 33 3 16 29 19 17 3 -13z m-895 -57 c0 -2 -7 -4 -15 -4 -8 0 -15 4 -15 10
0 5 7 7 15 4 8 -4 15 -8 15 -10z m230 -20 c0 -1 -5 -6 -12 -10 -7 -5 -8 -3 -3
6 6 10 4 12 -11 6 -10 -4 -15 -4 -11 0 4 4 1 14 -6 22 -9 11 -4 11 16 -2 15
-10 27 -20 27 -22z m599 -9 c-41 -45 -48 -45 -12 0 15 19 31 35 36 35 4 0 -7
-16 -24 -35z m788 -61 c10 -27 -14 -66 -40 -62 -17 2 -21 9 -19 27 5 45 45 70
59 35z m-2862 -3 c3 -5 1 -12 -5 -16 -5 -3 -10 1 -10 9 0 18 6 21 15 7z m25
-62 c0 -6 -4 -7 -10 -4 -5 3 -10 11 -10 16 0 6 5 7 10 4 6 -3 10 -11 10 -16z
m2889 -53 c-11 -19 -27 -40 -35 -46 -17 -15 -19 -6 -1 12 7 7 20 25 30 41 25
39 30 34 6 -7z m-429 -100 c0 -2 -8 -10 -17 -17 -16 -13 -17 -12 -4 4 13 16
21 21 21 13z m157 -22 c3 -8 0 -27 -6 -41 -9 -21 -14 -23 -26 -13 -12 10 -15
9 -15 -4 0 -10 -4 -15 -9 -12 -5 4 -11 3 -13 -2 -6 -15 -94 -78 -143 -104 -27
-14 -75 -33 -105 -43 -30 -10 -80 -28 -111 -41 -103 -42 -137 -2 -39 46 30 15
78 39 105 52 28 14 100 51 160 82 68 35 119 55 133 53 16 -3 22 1 22 13 0 32
36 43 47 14z m-407 -119 c0 -7 -98 -50 -135 -59 -42 -11 -60 -26 -43 -38 9 -6
5 -7 -10 -3 -16 5 -22 3 -20 -7 2 -8 -5 -12 -21 -10 -13 2 -21 0 -18 -5 4 -6
-24 -20 -61 -33 -90 -32 -307 -130 -412 -187 -127 -68 -252 -157 -329 -234
-73 -72 -208 -264 -203 -288 2 -8 -3 -32 -12 -55 -8 -23 -17 -50 -19 -61 -3
-11 -5 9 -6 45 -3 197 131 402 364 559 131 87 303 164 570 254 206 70 278 96
353 126 1 1 2 -1 2 -4z m839 -65 c0 -9 -4 -8 -9 5 -5 11 -9 27 -9 35 0 9 4 8
9 -5 5 -11 9 -27 9 -35z m-509 -14 c0 -2 -7 -7 -16 -10 -8 -3 -12 -2 -9 4 6
10 25 14 25 6z m519 -63 c0 -36 -2 -43 -9 -27 -7 18 -3 74 6 74 2 0 4 -21 3
-47z m-2698 -5 l23 -33 -27 24 c-15 14 -27 28 -27 33 0 15 8 8 31 -24z m2631
-44 c-2 -10 -10 -32 -17 -49 -15 -33 -18 -135 -4 -135 5 0 6 -7 2 -16 -5 -13
-7 -13 -14 -2 -7 11 -12 11 -30 -1 l-22 -13 20 34 c13 22 20 55 22 96 1 35 6
75 12 89 10 28 36 26 31 -3z m-2581 -21 c13 -16 12 -17 -3 -4 -17 13 -22 21
-14 21 2 0 10 -8 17 -17z m2630 -119 c-5 -16 -10 -21 -10 -12 -1 18 10 51 15
45 2 -1 -1 -16 -5 -33z m-17 -56 c-13 -44 -22 -52 -19 -17 2 18 4 35 4 37 1 1
6 2 12 2 6 0 8 -9 3 -22z m-161 -26 c-2 -10 -13 -24 -24 -30 -19 -12 -19 -12
-4 18 17 33 36 41 28 12z m-2642 -32 c11 -6 19 -21 19 -35 0 -32 64 -224 95
-286 29 -56 32 -78 8 -53 -22 21 -31 0 -11 -24 8 -9 22 -30 32 -47 l18 -30
-20 20 c-68 65 -172 298 -189 421 -5 37 -3 44 11 44 10 0 26 -5 37 -10z m2687
-2 c18 -18 15 -33 -15 -62 -23 -23 -28 -25 -41 -13 -12 12 -12 18 0 38 29 50
37 56 56 37z m70 -43 c-6 -14 -13 -23 -15 -21 -5 5 15 46 22 46 3 0 -1 -11 -7
-25z m-2464 -11 c5 -14 4 -15 -9 -4 -17 14 -19 20 -6 20 5 0 12 -7 15 -16z
m2286 -4 c-6 -11 -13 -20 -16 -20 -2 0 0 9 6 20 6 11 13 20 16 20 2 0 0 -9 -6
-20z m39 -24 c14 -17 5 -43 -20 -56 -24 -13 -29 -13 -29 4 0 23 19 66 29 66 4
0 14 -6 20 -14z m81 -50 c0 -3 -4 -8 -10 -11 -5 -3 -10 -1 -10 4 0 6 5 11 10
11 6 0 10 -2 10 -4z m-2128 -271 c9 -20 9 -20 -6 -1 -9 11 -16 27 -15 35 0 14
1 14 6 1 3 -8 10 -24 15 -35z m-333 -135 c7 0 9 -4 6 -10 -3 -5 1 -10 9 -10 9
0 16 -5 16 -10 0 -16 -31 3 -60 37 -17 19 -18 22 -4 10 11 -9 26 -17 33 -17z
m81 -73 c13 -9 20 -17 14 -17 -16 0 -54 30 -54 43 0 8 3 9 8 1 4 -5 18 -18 32
-27z m1515 -285 c-5 -4 -11 -13 -13 -21 -3 -13 19 -11 62 5 11 4 32 -9 64 -42
l47 -49 -80 -6 c-44 -4 -100 -12 -125 -18 -58 -14 -201 -15 -180 -1 13 8 13
10 1 10 -11 0 -10 4 5 16 10 8 13 13 7 9 -7 -3 -21 -2 -30 4 -16 8 -14 10 10
16 21 6 31 3 41 -11 13 -17 17 -17 82 11 61 26 65 30 45 39 -22 10 -22 10 11
27 33 17 72 25 53 11z m-1100 -12 c4 -6 -6 -10 -22 -10 -22 0 -25 2 -13 10 19
12 27 12 35 0z m16 -71 c12 -16 23 -20 39 -16 26 7 85 -20 113 -51 18 -20 17
-20 -40 -42 -93 -35 -209 -45 -335 -29 l-107 14 66 55 c36 30 85 69 109 87 44
32 45 32 92 18 25 -8 54 -24 63 -36z m456 -46 c-2 -5 -7 -16 -11 -27 -5 -14
-9 -16 -20 -7 -7 6 -17 7 -21 3 -5 -4 -5 1 -2 10 3 9 1 19 -6 22 -7 2 5 5 26
5 21 1 36 -2 34 -6z m-74 -82 c45 13 49 12 42 -10 -10 -32 12 -33 35 -1 18 25
25 28 53 23 18 -3 37 -10 43 -14 6 -5 14 -6 17 -2 4 3 7 -1 7 -10 0 -9 -35
-54 -77 -101 -43 -46 -85 -94 -94 -107 l-16 -24 -21 35 c-30 48 -45 129 -36
187 4 27 10 41 12 31 2 -13 9 -15 35 -7z m1796 -26 c3 -4 -3 -21 -13 -38 -81
-140 -112 -215 -161 -395 -57 -212 -109 -340 -178 -442 -112 -165 -260 -279
-453 -349 -73 -27 -150 -42 -357 -70 -43 -6 -91 -18 -107 -26 -17 -9 -30 -12
-30 -8 0 19 142 241 211 330 81 104 88 109 224 143 31 7 244 40 262 40 11 0 0
39 -13 44 -18 7 -167 -8 -244 -25 -27 -6 -56 -9 -62 -7 -14 5 197 220 322 330
60 53 73 69 63 79 -10 10 -17 10 -36 0 -48 -25 -155 -112 -247 -199 -52 -49
-96 -87 -98 -83 -2 6 28 114 55 193 6 21 -23 36 -38 21 -19 -19 -57 -137 -70
-218 -10 -61 -19 -88 -41 -115 -59 -72 -216 -277 -246 -320 -17 -25 -45 -61
-61 -80 l-31 -35 4 30 c3 17 7 78 10 136 17 327 194 645 463 827 172 117 438
213 669 242 70 9 192 5 203 -5z m-1635 -534 c8 -153 30 -303 73 -486 14 -60
36 -155 48 -210 36 -154 51 -390 36 -528 -28 -243 -87 -453 -197 -694 -29 -65
-36 -73 -71 -82 -21 -6 -47 -11 -58 -10 -35 0 -89 33 -103 61 -12 26 -8 38 62
180 117 237 173 427 196 655 15 149 1 316 -50 578 -48 250 -60 357 -60 534 l0
140 33 3 c17 2 44 3 58 4 l26 1 7 -146z m-1194 -70 c330 -54 587 -203 732
-423 111 -167 168 -365 168 -575 -1 -80 -2 -86 -16 -68 -8 11 -12 25 -9 33 2 7
1 10 -5 7 -5 -3 -14 5 -21 17 -34 67 -231 309 -315 388 -47 44 -63 68 -82 120
-46 133 -91 201 -117 180 -12 -10 -9 -21 15 -68 16 -31 34 -70 39 -85 l11 -29
-42 32 c-126 95 -288 186 -312 177 -28 -11 -17 -27 45 -65 138 -85 379 -270
379 -292 0 -4 -29 -3 -65 2 -35 5 -104 7 -152 6 -80 -3 -88 -5 -88 -23 0 -18
11 -21 140 -32 215 -18 245 -27 290 -80 120 -144 219 -294 254 -386 7 -19 5
-22 -18 -24 -43 -2 -98 8 -79 16 9 3 -18 7 -60 7 -107 3 -288 51 -415 112
-106 51 -228 140 -293 215 -68 80 -148 213 -206 342 -96 216 -158 334 -210
403 -41 54 -47 67 -36 78 37 36 290 44 468 15z m1020 -36 c0 -25 -2 -45 -5
-45 -9 0 -85 50 -85 56 0 6 61 33 78 34 8 0 12 -15 12 -45z m424 -747 c-24
-62 -34 -80 -34 -60 0 5 -2 17 -5 24 -5 12 47 98 59 98 3 0 -6 -28 -20 -62z
m14 -414 c18 -8 32 -19 32 -23 0 -5 -83 -51 -93 -51 -1 0 -1 20 1 45 4 50 12
53 60 29z m-577 -31 c13 -16 12 -17 -3 -4 -17 13 -22 21 -14 21 2 0 10 -8 17
-17z m114 -104 c28 -55 35 -78 29 -102 l-6 -31 -22 55 c-13 30 -25 68 -29 84
-3 17 -9 38 -12 48 -4 9 -4 17 -1 17 3 0 22 -32 41 -71z"/>
<path d="M3080 5336 c0 -2 8 -10 18 -17 15 -13 16 -12 3 4 -13 16 -21 21 -21
13z"/>
<path d="M3210 5814 c0 -14 41 -77 46 -72 7 8 -12 53 -30 67 -9 7 -16 10 -16
5z"/>
<path d="M3380 5636 c0 -2 8 -10 18 -17 15 -13 16 -12 3 4 -13 16 -21 21 -21
13z"/>
<path d="M3260 5613 c0 -13 29 -38 35 -31 3 3 -4 13 -15 23 -11 10 -20 13 -20
8z"/>
<path d="M2222 5235 c0 -16 2 -22 5 -12 2 9 2 23 0 30 -3 6 -5 -1 -5 -18z"/>
<path d="M2296 5112 c15 -10 23 -71 10 -75 -6 -3 -8 -7 -5 -11 3 -3 13 -4 22
0 13 4 14 10 7 24 -6 10 -10 30 -10 44 0 18 -5 26 -17 26 -11 0 -14 -3 -7 -8z"/>
<path d="M2196 5073 c5 -5 12 -12 16 -18 4 -6 8 -2 8 8 0 9 -7 17 -17 17 -9 0
-12 -3 -7 -7z"/>
<path d="M2230 5025 c8 -11 25 -30 37 -43 13 -14 20 -29 17 -34 -4 -6 4 -5 16
2 18 9 21 9 15 0 -5 -8 -3 -11 6 -8 21 7 22 32 1 43 -11 6 -39 21 -63 34 -36
19 -41 21 -29 6z"/>
<path d="M2530 4790 c-8 -5 -12 -12 -9 -15 4 -3 12 1 19 10 14 17 11 19 -10 5z"/>
<path d="M2520 4740 c0 -5 5 -10 11 -10 5 0 7 5 4 10 -3 6 -8 10 -11 10 -2 0
-4 -4 -4 -10z"/>
<path d="M5053 2858 c-5 -7 -22 -41 -38 -76 -22 -48 -26 -65 -17 -74 10 -10
16 -8 31 7 24 27 64 123 57 141 -7 17 -21 18 -33 2z"/>
<path d="M4921 2617 c-11 -18 -31 -43 -45 -56 -31 -29 -34 -61 -7 -61 24 0
111 103 111 131 0 31 -36 23 -59 -14z"/>
<path d="M2490 2194 c0 -28 79 -134 100 -134 30 0 24 21 -26 88 -44 60 -74 78
-74 46z"/>
<path d="M2634 2019 c-8 -14 55 -79 77 -79 32 0 30 18 -8 54 -39 37 -57 44
-69 25z"/>
<path d="M5811 5016 c-6 -8 -21 -47 -32 -87 -11 -41 -29 -88 -40 -106 -26 -41
-84 -92 -121 -105 -32 -11 -51 -39 -42 -61 3 -8 24 -23 47 -33 89 -40 119 -81
152 -209 20 -77 22 -80 49 -80 34 0 38 7 66 103 24 85 68 141 141 177 69 36
75 69 16 97 -85 40 -134 114 -156 233 -6 32 -16 64 -22 71 -15 18 -43 18 -58
0z m48 -196 c21 -57 77 -130 111 -143 12 -5 11 -8 -5 -18 -38 -23 -103 -98
-116 -133 -15 -42 -24 -45 -33 -13 -9 39 -66 115 -102 138 l-35 21 29 18 c42
26 90 88 110 143 9 26 17 47 18 47 1 0 11 -27 23 -60z"/>
<path d="M1792 4491 c-38 -24 -72 -76 -72 -110 0 -20 -3 -22 -22 -16 -13 4
-47 10 -75 12 -95 9 -153 -51 -153 -156 0 -90 60 -170 168 -225 67 -34 228 -79
257 -72 19 5 31 26 63 109 54 138 65 180 66 262 1 123 -57 204 -153 212 -34 3
-54 -1 -79 -16z m107 -67 c13 -9 29 -32 37 -50 18 -43 18 -49 -1 -34 -12 10
-15 9 -16 -4 -3 -30 -4 -34 -13 -43 -5 -5 -6 -3 -2 5 4 6 3 12 -2 12 -6 0 -8
10 -6 23 4 21 4 21 -6 -2 -11 -26 1 -51 26 -51 8 0 15 -10 16 -22 0 -13 4 -3
8 22 l7 45 1 -45 c0 -25 -3 -54 -7 -65 -7 -17 -9 -16 -15 9 -4 16 -9 26 -11
24 -3 -2 0 -21 6 -43 10 -33 7 -48 -22 -122 -32 -84 -32 -84 -63 -77 -40 8
-68 23 -62 33 3 4 -4 13 -14 21 -10 8 -16 18 -13 23 3 5 0 7 -8 5 -8 -3 -13
-11 -12 -17 2 -6 -3 -11 -10 -11 -8 0 -7 -4 3 -10 25 -16 6 -11 -41 11 -62 30
-73 40 -57 52 10 7 9 8 -3 4 -23 -8 -66 41 -74 83 -20 112 78 144 170 56 25
-23 45 -37 45 -30 0 6 7 14 15 18 8 3 15 13 15 22 0 12 3 14 13 5 11 -8 13 -4
9 22 -4 27 -6 29 -12 12 -7 -20 -7 -20 -12 0 -7 35 10 89 37 113 31 26 43 27
74 6z"/>
<path d="M1823 4395 c0 -7 6 -11 14 -8 7 3 13 6 13 8 0 2 -6 5 -13 8 -8 3 -14
-1 -14 -8z"/>
<path d="M1880 4400 c-9 -6 -10 -10 -3 -10 6 0 15 5 18 10 8 12 4 12 -15 0z"/>
<path d="M1620 4266 c0 -2 7 -7 16 -10 8 -3 12 -2 9 4 -6 10 -25 14 -25 6z"/>
<path d="M1566 4197 c3 -10 9 -15 12 -12 3 3 0 11 -7 18 -10 9 -11 8 -5 -6z"/>
<path d="M1700 4160 c0 -5 -8 -10 -19 -10 -25 0 -48 -27 -34 -41 8 -8 11 -6
10 7 -2 14 4 19 23 17 19 -1 26 4 27 18 1 10 0 19 -3 19 -2 0 -4 -4 -4 -10z"/>
<path d="M1877 4097 c-4 -10 -7 -26 -7 -35 1 -15 2 -15 11 1 6 10 9 25 7 35
-3 16 -4 15 -11 -1z"/>
<path d="M1840 4025 c0 -8 4 -15 9 -15 5 0 11 7 15 15 3 9 0 15 -9 15 -8 0
-15 -7 -15 -15z"/>











</g>
</svg>
'''

TOKEN_RE = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?|-")


def parse_path(d):
    """Đổi chuỗi lệnh 'd' của SVG path thành danh sách các subpath (điểm float còn ở toạ độ path)."""
    tokens = TOKEN_RE.findall(d)
    i = 0
    cur = (0.0, 0.0)
    start = (0.0, 0.0)
    cmd = None
    prev_ctrl = None
    subpaths = []
    pts = []

    def num():
        nonlocal i
        v = float(tokens[i])
        i += 1
        return v

    while i < len(tokens):
        t = tokens[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
        if cmd in ("M", "m"):
            x, y = num(), num()
            if cmd == "m":
                x, y = cur[0] + x, cur[1] + y
            cur = (x, y)
            start = cur
            if pts:
                subpaths.append(pts)
            pts = [cur]
            cmd = "L" if cmd == "M" else "l"
            prev_ctrl = None
        elif cmd in ("L", "l"):
            x, y = num(), num()
            if cmd == "l":
                x, y = cur[0] + x, cur[1] + y
            cur = (x, y)
            pts.append(cur)
            prev_ctrl = None
        elif cmd in ("H", "h"):
            x = num()
            if cmd == "h":
                x = cur[0] + x
            cur = (x, cur[1])
            pts.append(cur)
            prev_ctrl = None
        elif cmd in ("V", "v"):
            y = num()
            if cmd == "v":
                y = cur[1] + y
            cur = (cur[0], y)
            pts.append(cur)
            prev_ctrl = None
        elif cmd in ("C", "c"):
            x1, y1, x2, y2, x, y = [num() for _ in range(6)]
            if cmd == "c":
                x1 += cur[0]; y1 += cur[1]; x2 += cur[0]; y2 += cur[1]; x += cur[0]; y += cur[1]
            p0, p1, p2, p3 = cur, (x1, y1), (x2, y2), (x, y)
            n = max(8, min(40, int((math.dist(p0, p1) + math.dist(p1, p2) + math.dist(p2, p3)) / 14)))
            for k in range(1, n + 1):
                tt = k / n
                u = 1 - tt
                pts.append((u ** 3 * p0[0] + 3 * u * u * tt * p1[0] + 3 * u * tt * tt * p2[0] + tt ** 3 * p3[0],
                            u ** 3 * p0[1] + 3 * u * u * tt * p1[1] + 3 * u * tt * tt * p2[1] + tt ** 3 * p3[1]))
            cur = p3
            prev_ctrl = p2
        elif cmd in ("Z", "z"):
            if pts:
                pts.append(start)
                subpaths.append(pts)
                pts = []
            cur = start
            prev_ctrl = None
        else:
            raise RuntimeError("Lệnh SVG chưa hỗ trợ: " + str(cmd))

    if pts:
        subpaths.append(pts)
    return subpaths


def extract_paths(src):
    """Lấy tất cả phần tử <path> trong SVG (đúng thứ tự vẽ của bản gốc)."""
    return [parse_path(d) for d in re.findall(r'<path[^>]*d="([^"]+)"', src)]


def to_user(p):
    """Toạ độ path -> hệ toạ độ 736x736 của SVG (trục y lật xuống như transform gốc)."""
    return (p[0] * 0.1, 736.0 - p[1] * 0.1)


def perimeter(pts):
    return sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:]))


def resample(pts, spacing):
    """Rải điểm đều nhau dọc polyline để đặt hạt viền."""
    out = [pts[0]]
    last = pts[0]
    for p in pts[1:]:
        while True:
            d = math.dist(last, p)
            if d < spacing:
                break
            last = (last[0] + (p[0] - last[0]) * spacing / d,
                    last[1] + (p[1] - last[1]) * spacing / d)
            out.append(last)
    return out


# Khung vẽ: khớp tỉ lệ và vị trí đóa hồng SVG lên canvas 760x960
SCALE = 0.98
FIG_CX, FIG_CY = 372.5, 368.0         # Tâm hình hoa trong toạ độ SVG
CENTER_X, CENTER_Y = WIDTH // 2, 435  # Tâm đóa hồng trên màn hình


def to_screen(p):
    return (CENTER_X + (p[0] - FIG_CX) * SCALE, CENTER_Y + (p[1] - FIG_CY) * SCALE)


def is_green(x, y):
    """Phân vùng màu: cành, lá, gai ở dưới đài hoa -> xanh; phần bầu nhụy phía trên -> hồng."""
    t = (x - 372.0) / 100.0
    yb = 375.0 + 55.0 * max(0.0, 1.0 - t * t) ** 2
    return y > yb


def build_name_dots(text, size, right_x, bottom_y, color):
    """Chữ ký: render chữ bằng font hệ thống rồi rải hạt men theo xương nét chữ."""
    font = None
    for name in ("Segoe Print", "Segoe UI", "Arial", "Tahoma", "Verdana"):
        f = pygame.font.SysFont(name, size)
        metrics = f.metrics(text)
        if metrics and all(m is not None for m in metrics):
            font = f
            break
    if font is None:
        font = pygame.font.Font(None, size)

    surf = font.render(text, True, (255, 255, 255))
    w, h = surf.get_size()
    ox = right_x - w
    oy = bottom_y - h

    # Mỗi dòng quét tìm đoạn đậm, lấy mẫu dọc theo xương nét, giữ khoảng cách tối thiểu 2.6px
    min_d = 2.6
    md2 = min_d * min_d
    kept = []
    for row in range(h):
        xx = 0
        while xx < w:
            if surf.get_at((xx, row))[3] > 90:
                x0 = xx
                while xx < w and surf.get_at((xx, row))[3] > 90:
                    xx += 1
                x = x0 + 0.5
                while x < xx:
                    ok = True
                    for kx, ky in kept:
                        dx = kx - x
                        dy = ky - row
                        if dx * dx + dy * dy < md2:
                            ok = False
                            break
                    if ok:
                        kept.append((x, row))
                    x += min_d * 0.9
            else:
                xx += 1

    dots = []
    for px, py in kept:
        jx = ox + px + random.uniform(-0.5, 0.5)
        jy = oy + py + random.uniform(-0.5, 0.5)
        dots.append(StippleDot(jx - CENTER_X, jy - CENTER_Y, color,
                               random.uniform(1.3, 1.5), True,
                               random.uniform(0, math.pi * 2)))
    return dots


# -------------------------------------------------------------
# 2. LỚP HẠT CHẤM VŨ TRỤ
# -------------------------------------------------------------
PALETTE = (OUTLINE_ROSE, PETAL_BASE, OUTLINE_GREEN, LEAF_BASE,
           STAR_GOLD, HEART_PINK, TEXT_LILAC)
_COLOR_INDEX = {c: i for i, c in enumerate(PALETTE)}
_SPRITES = [[[None] * 32 for _ in range(2)] for _ in range(len(PALETTE))]


class StippleDot:
    __slots__ = ("x", "y", "ci", "rad", "hw", "phase")

    def __init__(self, x, y, color, size, is_outline, phase):
        self.x = x                        # toạ độ tương đối so với tâm đóa hồng
        self.y = y
        self.ci = _COLOR_INDEX[color]     # chỉ số màu trong PALETTE
        self.rad = 2 if size >= 1.5 else 1
        self.hw = self.rad + 2            # nửa kích thước sprite
        self.phase = phase


def get_sprite(ci, rad, bucket):
    """Sprite tròn khử răng cưa, cache theo (màu, bán kính, mức alpha) để vẽ nhanh mỗi frame."""
    spr = _SPRITES[ci][rad - 1][bucket]
    if spr is None:
        col = PALETTE[ci]
        ss = 4
        dim = rad * 2 + 4
        big = pygame.Surface((dim * ss, dim * ss), pygame.SRCALPHA)
        pygame.draw.circle(big, (col[0], col[1], col[2], bucket * 8),
                           (dim * ss // 2, dim * ss // 2), rad * ss)
        spr = pygame.transform.smoothscale(big, (dim, dim))
        _SPRITES[ci][rad - 1][bucket] = spr
    return spr


# -------------------------------------------------------------
# 3. RẢI HẠT THEO TỪNG LỚP CỦA BẢN VẼ SVG
# -------------------------------------------------------------
def build_colored_rose():
    random.seed(42)
    paths = extract_paths(SVG_SRC)
    user_paths = [[[to_user(p) for p in s] for s in subs] for subs in paths]

    fig = user_paths[0]                                   # đóa hồng + cành + lá + chi tiết
    marks = [s for p in user_paths[1:15] for s in p]      # nét phụ quanh nụ hoa
    star = list(user_paths[15])                           # ngôi sao 4 cánh bên phải
    heart = list(user_paths[16])                          # trái tim bên trái
    heart_dots = [s for p in user_paths[17:24] for s in p]  # chấm trang trí trong tim

    fills = []     # hạt ruột (hồng/xanh/vàng) — vẽ dưới
    glows = []     # hạt viền sáng — vẽ trên
    glow_pts = []  # điểm đường viền (để chừa khoảng trống cho hạt fill không đè lên)

    def add_glow(p_user, col, size):
        sx, sy = to_screen(p_user)
        glows.append(StippleDot(sx - CENTER_X, sy - CENTER_Y, col, size, True,
                                random.uniform(0, math.pi * 2)))
        glow_pts.append(p_user)

    def center_of(s):
        return (sum(p[0] for p in s) / len(s), sum(p[1] for p in s) / len(s))

    # --- A. VIỀN SÁNG CHO TOÀN BỘ ĐƯỜNG NÉT CỦA HÌNH SVG ---
    for idx, s in enumerate(fig):
        per = perimeter(s)
        spacing = 2.2 if per < 40 else 4.6
        size = 2.0 if per < 40 else 2.2
        if idx == 0:
            # Đường bao ngoài của cả đóa hoa: đổi màu hồng/xanh theo vị trí
            for p in resample(s, spacing):
                add_glow(p, OUTLINE_GREEN if is_green(p[0], p[1]) else OUTLINE_ROSE, size)
        else:
            c = center_of(s)
            col = OUTLINE_GREEN if is_green(c[0], c[1]) else OUTLINE_ROSE
            for p in resample(s, spacing):
                add_glow(p, col, size)

    for s in marks:
        c = center_of(s)
        col = OUTLINE_GREEN if is_green(c[0], c[1]) else OUTLINE_ROSE
        for p in resample(s, 2.2):
            add_glow(p, col, 2.0)

    for s in star:
        for p in resample(s, 3.2):
            add_glow(p, STAR_GOLD, 2.3)

    for i, s in enumerate(heart):
        col = HEART_PINK if i > 0 else OUTLINE_ROSE
        for p in resample(s, 3.0 if i == 0 else 2.2):
            add_glow(p, col, 2.3 if i == 0 else 1.9)

    for s in heart_dots:
        for p in resample(s, 2.2):
            add_glow(p, OUTLINE_ROSE, 1.8)

    # --- B. LƯỚI CHỪA KHOẢNG TRỐNG QUANH NÉT VẼ ---
    CELL = 5.0
    grid = {}
    for p in glow_pts:
        grid.setdefault((int(p[0] // CELL), int(p[1] // CELL)), []).append(p)

    def excluded(x, y, r):
        r2 = r * r
        cx = int(x // CELL)
        cy = int(y // CELL)
        for i in (cx - 1, cx, cx + 1):
            for j in (cy - 1, cy, cy + 1):
                for p in grid.get((i, j), ()):
                    dx = p[0] - x
                    dy = p[1] - y
                    if dx * dx + dy * dy < r2:
                        return True
        return False

    def fill_region(contour, col_fn, size_lo, size_hi, step, keep, r):
        """Rải hạt ngẫu nhiên bên trong một đường bao kín (quét theo từng dòng scanline)."""
        edges = []
        for a, b in zip(contour[:-1], contour[1:]):
            if abs(a[1] - b[1]) < 1e-9:
                continue
            edges.append((a[0], a[1], b[0], b[1]))
        y_min = min(p[1] for p in contour)
        y_max = max(p[1] for p in contour)

        def spans_at(y):
            xs = []
            for x1, y1, x2, y2 in edges:
                if (y1 > y) != (y2 > y):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            return [(xs[k], xs[k + 1]) for k in range(0, len(xs) - 1, 2)]

        y = y_min + 1.0
        while y < y_max:
            yj = y + random.uniform(-1.4, 1.4)
            for xa, xb in spans_at(yj):
                L = xb - xa
                if L < 2.0:
                    continue
                n = max(1, int(L / step))
                st = L / n
                for k in range(n):
                    x = xa + (k + 0.5) * st + random.uniform(-1.3, 1.3)
                    yy = yj + random.uniform(-1.8, 1.8)
                    if excluded(x, yy, r) or random.random() > keep:
                        continue
                    sx, sy = to_screen((x, yy))
                    fills.append(StippleDot(sx - CENTER_X, sy - CENTER_Y, col_fn(x, yy),
                                            random.uniform(size_lo, size_hi), False,
                                            random.uniform(0, math.pi * 2)))
            y += step

    # --- C. RUỘT HOA HỒNG, CÀNH, LÁ (HỒNG / XANH THEO VÙNG) ---
    fill_region(fig[0], lambda x, y: LEAF_BASE if is_green(x, y) else PETAL_BASE,
                1.45, 1.8, step=3.9, keep=0.89, r=4.3)

    # Ruột trái tim và ngôi sao
    fill_region(heart[0], lambda x, y: HEART_PINK, 1.3, 1.55, step=2.5, keep=0.95, r=2.8)
    fill_region(star[0], lambda x, y: STAR_GOLD, 1.3, 1.55, step=2.4, keep=0.95, r=2.8)

    # --- D. CHỮ KÝ "TỜ CODER" (thay cho chữ ký cũ trong SVG) ---
    glows.extend(build_name_dots("Tờ coder", 30, 712, 776, TEXT_LILAC))

    # Nạp sẵn toàn bộ sprite (màu x bán kính x mức alpha) để vòng lặp render chỉ việc blit
    for ci in range(len(PALETTE)):
        for rad in (1, 2):
            for b in range(32):
                get_sprite(ci, rad, b)

    return fills, glows


# -------------------------------------------------------------
# 4. KHỞI TẠO NỀN SAO VÀ VÒNG LẶP RENDER
# -------------------------------------------------------------
bg_stars = [
    (random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.8, 2.2),
     random.uniform(0.02, 0.06), random.uniform(0, math.pi * 2))
    for _ in range(160)
]
_STAR_CACHE = {}

rose_fills, rose_glows = build_colored_rose()

running = True
angle_sway = 0.0

while running:
    dt = clock.tick(60) / 1000.0
    angle_sway += 0.035

    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            running = False

    screen.fill(SPACE_BG)

    # 1. Bầu trời sao nhấp nháy
    t_val = pygame.time.get_ticks() * 0.005
    for sx, sy, s_rad, s_spd, s_phase in bg_stars:
        s_alpha = int((math.sin(t_val * s_spd * 20.0 + s_phase) + 1) * 85 + 60)
        key = (int(s_rad), s_alpha >> 4)
        s_surf = _STAR_CACHE.get(key)
        if s_surf is None:
            s_surf = pygame.Surface((6, 6), pygame.SRCALPHA)
            pygame.draw.circle(s_surf, (215, 235, 255, key[1] * 16), (3, 3), key[0])
            _STAR_CACHE[key] = s_surf
        screen.blit(s_surf, (sx - 3, sy - 3))

    # 2. Đung đưa bồng bềnh 3D
    sway = math.sin(angle_sway) * 0.025
    cs, sn = math.cos(sway), math.sin(sway)

    # 3. Vẽ toàn bộ hạt chấm tạo nên đóa hoa (toạ độ xoay quanh tâm)
    ticks = pygame.time.get_ticks()
    tick4 = ticks * 0.004
    tick5 = ticks * 0.005
    sin = math.sin
    blit = screen.blit
    sprites = _SPRITES
    cx, cy = CENTER_X, CENTER_Y

    for d in rose_fills:
        px = cx + d.x * cs - d.y * sn
        py = cy + d.x * sn + d.y * cs
        b = int((sin(tick4 + d.phase) + 1) * 30 + 165) >> 3
        blit(sprites[d.ci][d.rad - 1][b], (px - d.hw, py - d.hw))

    for d in rose_glows:
        px = cx + d.x * cs - d.y * sn
        py = cy + d.x * sn + d.y * cs
        b = int((sin(tick5 + d.phase) + 1) * 11.5 + 232) >> 3
        blit(sprites[d.ci][d.rad - 1][b], (px - d.hw, py - d.hw))

    pygame.display.flip()

pygame.quit()
sys.exit()
