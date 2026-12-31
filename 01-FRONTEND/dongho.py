import math
import random
import tkinter as tk
from datetime import datetime

# ---------------------------------------------------------------- Settings
WIDTH, HEIGHT = 1000, 750
CX, CY = WIDTH // 2, 365
DELAY = 16  # ms per frame (~60 FPS)

# ---------------------------------------------------------------- Colors
BG = (4, 5, 20)
WHITE = (255, 255, 255)
CYAN = (0, 230, 255)
GOLD = (255, 200, 50)
GREEN = (0, 255, 170)
ORBIT = (35, 45, 75)
EYE = (90, 50, 10)
BLUSH = (255, 140, 150)

EARTH = (60, 140, 255)    # hours
VENUS = (255, 160, 60)    # minutes
URANUS = (100, 240, 230)  # seconds


def hx(c):
    return f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return hx(tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))


# ---------------------------------------------------------------- Window
root = tk.Tk()
root.title("Orbit Clock | Created by Poorna")
root.resizable(False, False)
canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=hx(BG), highlightthickness=0)
canvas.pack()

# ---------------------------------------------------------------- Background stars
stars = []
for _ in range(170):
    x, y = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    s = random.choice([1, 1, 1, 2, 2, 3])
    stars.append(canvas.create_oval(x, y, x + s, y + s, fill="white", outline=""))

# ---------------------------------------------------------------- Orbit rings
HOUR_R, MIN_R, SEC_R = 105, 175, 245

rings = {}
for name, radius, color in (("hour", HOUR_R, EARTH), ("min", MIN_R, VENUS), ("sec", SEC_R, URANUS)):
    canvas.create_oval(CX - radius, CY - radius, CX + radius, CY + radius, outline=hx(ORBIT), width=1)
    arc = canvas.create_arc(
        CX - radius, CY - radius, CX + radius, CY + radius,
        start=90, extent=0, style="arc", outline=mix(BG, color, 0.45), width=2,
    )
    rings[name] = arc

# Second ticks around the outer ring
for i in range(60):
    a = math.tau * i / 60 - math.pi / 2
    big = i % 5 == 0
    r1, r2 = SEC_R + 12, SEC_R + (24 if big else 18)
    canvas.create_line(
        CX + math.cos(a) * r1, CY + math.sin(a) * r1,
        CX + math.cos(a) * r2, CY + math.sin(a) * r2,
        fill=mix(BG, WHITE, 0.55 if big else 0.25), width=2 if big else 1,
    )

for label, ang in (("12", -90), ("3", 0), ("6", 90), ("9", 180)):
    a = math.radians(ang)
    canvas.create_text(
        CX + math.cos(a) * (SEC_R + 42), CY + math.sin(a) * (SEC_R + 42),
        text=label, font=("Arial", 13, "bold"), fill=mix(BG, WHITE, 0.6),
    )

# ---------------------------------------------------------------- Sun with a cute face
for r, t in ((70, 0.10), (58, 0.18), (48, 0.30)):
    canvas.create_oval(CX - r, CY - r, CX + r, CY + r, fill=mix(BG, GOLD, t), outline="")
canvas.create_oval(CX - 38, CY - 38, CX + 38, CY + 38, fill=hx(GOLD), outline="")

# blush, eyes, smile
for dx in (-24, 24):
    canvas.create_oval(CX + dx - 7, CY + 6, CX + dx + 7, CY + 14, fill=hx(BLUSH), outline="")
eyes = [canvas.create_oval(CX + dx - 4, CY - 10, CX + dx + 4, CY - 2, fill=hx(EYE), outline="") for dx in (-13, 13)]
canvas.create_arc(CX - 12, CY - 4, CX + 12, CY + 16, start=200, extent=140,
                  style="arc", outline=hx(EYE), width=3)


# ---------------------------------------------------------------- Planets
def make_planet(color, size):
    glow = [
        canvas.create_oval(0, 0, 1, 1, fill=mix(BG, color, t), outline="")
        for t in (0.12, 0.22, 0.40)
    ]
    body = canvas.create_oval(0, 0, 1, 1, fill=hx(color), outline="")
    label = canvas.create_text(0, 0, text="", font=("Arial", 10, "bold"), fill="white")
    return {"glow": glow, "body": body, "label": label, "size": size}


def place_planet(p, x, y, text):
    s = p["size"]
    for item, k in zip(p["glow"], (2.8, 2.0, 1.45)):
        canvas.coords(item, x - s * k, y - s * k, x + s * k, y + s * k)
    canvas.coords(p["body"], x - s, y - s, x + s, y + s)
    canvas.coords(p["label"], x, y + s + 14)
    canvas.itemconfig(p["label"], text=text)


hour_planet = make_planet(EARTH, 9)
min_planet = make_planet(VENUS, 8)
sec_planet = make_planet(URANUS, 6)

# fading trail behind the seconds planet
TRAIL = 14
trail = [canvas.create_oval(0, 0, 1, 1, fill="", outline="") for _ in range(TRAIL)]

# ---------------------------------------------------------------- Text
canvas.create_text(WIDTH // 2, 36, text="ORBIT CLOCK", font=("Arial", 26, "bold"), fill=hx(CYAN))
digital = canvas.create_text(WIDTH // 2, 668, text="", font=("Arial", 30, "bold"), fill="white")
date_text = canvas.create_text(WIDTH // 2, 700, text="", font=("Arial", 13), fill=mix(BG, WHITE, 0.6))
canvas.create_text(WIDTH // 2, 728, text="Created by Poorna", font=("Arial", 14, "bold"), fill=hx(GREEN))
canvas.create_text(12, 738, text="ESC = quit", font=("Arial", 10), fill="#6e7896", anchor="w")

# ---------------------------------------------------------------- Animation
state = {"blink": 0, "next_blink": 150, "tick": 0}


def pos(radius, fraction):
    a = fraction * math.tau - math.pi / 2
    return CX + math.cos(a) * radius, CY + math.sin(a) * radius


def frame():
    now = datetime.now()
    state["tick"] += 1

    sec = now.second + now.microsecond / 1_000_000
    minute = now.minute + sec / 60
    hour = (now.hour % 12) + minute / 60

    f_sec, f_min, f_hour = sec / 60, minute / 60, hour / 12

    # planets
    place_planet(hour_planet, *pos(HOUR_R, f_hour), "HOUR")
    place_planet(min_planet, *pos(MIN_R, f_min), "MIN")
    place_planet(sec_planet, *pos(SEC_R, f_sec), "SEC")

    # progress arcs
    for key, f in (("hour", f_hour), ("min", f_min), ("sec", f_sec)):
        canvas.itemconfig(rings[key], extent=-max(0.1, min(359.9, f * 360)))

    # seconds trail
    for i, item in enumerate(trail):
        tx, ty = pos(SEC_R, f_sec - (i + 1) * 0.0022)
        r = max(1, 4 - i * 0.25)
        canvas.coords(item, tx - r, ty - r, tx + r, ty + r)
        canvas.itemconfig(item, fill=mix(BG, URANUS, 0.6 * (1 - i / TRAIL)))

    # digital time + date
    canvas.itemconfig(digital, text=now.strftime("%I:%M:%S %p").lstrip("0"))
    canvas.itemconfig(date_text, text=now.strftime("%A, %d %B %Y"))

    # sun blink
    if state["tick"] >= state["next_blink"]:
        state["blink"] = 7
        state["next_blink"] = state["tick"] + random.randint(150, 320)
    h = 1 if state["blink"] > 0 else 8
    if state["blink"] > 0:
        state["blink"] -= 1
    for item, dx in zip(eyes, (-13, 13)):
        canvas.coords(item, CX + dx - 4, CY - 6 - h / 2, CX + dx + 4, CY - 6 + h / 2)

    # twinkle
    for item in random.sample(stars, 5):
        canvas.itemconfig(item, fill=random.choice(["white", "#9aa5d0", "#5a648c", "#cfd8ff"]))

    root.after(DELAY, frame)


root.bind("<Escape>", lambda _e: root.destroy())
frame()
root.mainloop()
