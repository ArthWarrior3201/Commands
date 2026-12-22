"""Local-time theme selection and the animated desktop panorama."""
import math
import random
import tkinter as tk
from datetime import datetime

CUTOFF = datetime(2026, 12, 31, 18, 57)
PALETTES = {
    "Rainbow": ("#151627", "#1e2036", "#30334d", "#c4b5ff", "#acaec9"),
    "Hacker": ("#071310", "#10231d", "#1e4134", "#65f7a4", "#95bca8"),
    "Christmas": ("#101c24", "#192c37", "#294552", "#91ebc7", "#a3bdc6"),
}


def themes(now):
    return [name for name in PALETTES if name != "Christmas" or now < CUTOFF]


def selected_theme(saved, now):
    if not saved and now < CUTOFF:
        return "Christmas"
    return saved if saved in themes(now) else "Rainbow"


def blend(a, b, amount):
    result = "#"
    for index in (1, 3, 5):
        start = int(a[index:index+2], 16)
        end = int(b[index:index+2], 16)
        result += f"{round(start + (end - start) * amount):02x}"
    return result


class Sky(tk.Canvas):
    def __init__(self, parent, font):
        super().__init__(parent, height=166, highlightthickness=0, bd=0)
        self.title_font = font
        self.name = "Rainbow"
        self.tick = 0
        self.bind("<Configure>", lambda _: self.draw())
        self.after(80, self.animate)

    def draw(self):
        self.delete("all")
        width, height = self.winfo_width(), self.winfo_height()
        if width < 10:
            return
        winter = self.name == "Christmas"
        hacker = self.name == "Hacker"
        top, bottom = (("#030d15", "#04503c") if hacker else
                       ("#121937", "#4c9dbe") if winter else ("#130e38", "#b34d99"))
        for y in range(height):
            self.create_line(0, y, width, y, fill=blend(top, bottom, y / height))
        rng = random.Random(120)
        if hacker:
            for i in range(-16, 17):
                self.create_line(width*.7, 83, width*.7+i*88, height, fill="#14664d")
            for i in range(10):
                y = 88+i*i
                self.create_line(0,y,width,y,fill="#155944")
            for r in (36,44,58,68):
                self.create_arc(154-r,80-r,154+r,80+r,start=225,extent=203,
                                outline="#168760",style="arc",width=2)
        if not hacker:
            for _ in range(width // 9):
                x, y = rng.randrange(width), rng.randrange(height)
                self.create_line(x, y, x+1, y+1, fill="#d6e9f6")
            cx = int(width * .77)
            for j in range(36):
                x = rng.randrange(width)
                y = rng.randrange(5,100)
                self.create_line(x-2,y,x+3,y,fill="#faf1cf")
                self.create_line(x,y-2,x,y+3,fill="#faf1cf")
            if winter:
                for i in range(26):
                    x = i * width / 25
                    y = 9 + 12*math.sin(i*math.pi/8)**2
                    self.create_line(x,y,x+width/25,9+12*math.sin((i+1)*math.pi/8)**2,fill="#8791af")
                    color = ("#fd7995","#ffd781","#95f8d8","#b69bf9")[i%4]
                    self.create_oval(x-5,y-2,x+5,y+9,fill=blend(top,color,.28),outline="")
                    self.create_oval(x-2,y,x+2,y+6,fill=color,outline="")
            else:
                for i in range(24):
                    r = 68-i*2
                    self.create_oval(cx-r,122-r,cx+r,122+r,fill=blend("#91578c","#ffe5ac",i/23),outline="")
                for i in range(7):
                    y=95+i*8
                    self.create_line(cx-47,y,cx+47,y,fill="#925b90",width=2)
            if winter:
                for size in range(58, 29, -2):
                    color = blend("#244760", "#76a0af", (58-size)/28)
                    self.create_oval(cx-size, 65-size, cx+size, 65+size, fill=color, outline="")
                self.create_oval(cx-29, 36, cx+29, 94, fill="#ffefd1", outline="")
            else:
                for i, color in enumerate(("#ff7f94","#ffaf6d","#ffe591","#82edbb","#67cdfa","#a197ff","#e8afff")):
                    r = 136 - i * 10
                    self.create_arc(cx-r, 164-r, cx+r, 164+r, start=0, extent=180,
                                    style="arc", width=9, outline=color)
            for layer, color in enumerate(("#31556a","#203e50","#142b39") if winter
                                          else ("#574877","#383561","#24253f")):
                points = [(0, height)]
                for x in range(-20, width+60, 32):
                    y = height-56 + 19*layer + rng.randrange(-11, 12) + 9*math.sin(x/66+layer)
                    points.append((x, y))
                    if winter and layer > 0:
                        self.tree(x, y+4, rng.randrange(18, 48), color)
                self.create_polygon(*points, (width, height), fill=color, outline="")
            if winter:
                for i in range(3):
                    x = width-145 + 48*i
                    y = height-38-i%2*13
                    self.create_rectangle(x,y,x+34,y+30,fill="#392d45",outline="")
                    self.create_polygon(x-6,y,x+17,y-18,x+40,y,fill="#d6f4fd")
                    for offset in (4,22):
                        self.create_rectangle(x+offset,y+7,x+offset+7,y+17,fill="#ffcf72",outline="")
                self.santa(cx-69, height-63)
        label = {"Christmas":"Merry Christmas", "Hacker":"Matrix", "Rainbow":"Spectrum"}[self.name]
        self.create_text(26, 62, anchor="w", text=label, fill="#eefff9",
                         font=(self.title_font, 29, "bold"))
        self.create_text(28, 99, anchor="w", text="Commands 1.2   /   Odus 1.2",
                         font=(self.title_font, 14), fill="#d6f5ed")

    def tree(self, x, y, size, color):
        for offset, radius in ((1, .19), (.72, .26), (.43, .33)):
            peak = y - size * offset
            self.create_polygon(x, peak, x-size*radius, peak+size*.52,
                                x+size*radius, peak+size*.52, fill=color, outline="")

    def santa(self, x, y):
        # A tiny scarf, hat, beard and boots drawn on a three-pixel grid.
        sprite = [
            "       rrrrrr  ", "      rrrrrrrr ", "     rrrrrr  ww",
            "    wwwwwwww ww", "    wppppppw   ", "    wpkppkpw   ",
            "    wwppppww   ", "   rrwwppwwrr  ", "  rrrrwwwwrrrr ",
            "  wrrrrwwrrrrw ", "  kkkkkggkkkkk ", "   rrrrggrrrr  ",
            "   wwwwwwwwww  ", "    kk    kk   ", "   kkk    kkk  ",
        ]
        colors = dict(r="#f05256", w="#fff9ed", p="#ffc79c", k="#182536", g="#ffcd5f")
        for row, line in enumerate(sprite):
            for column, value in enumerate(line):
                if value in colors:
                    left, top = x+column*3, y+row*3
                    self.create_rectangle(left, top, left+3, top+3, fill=colors[value], outline="")

    def animate(self):
        self.after(95, self.animate)
        if not self.winfo_viewable() or self.name == "Rainbow":
            return
        self.tick += 1
        self.delete("motion")
        w, h = self.winfo_width(), self.winfo_height()
        rng = random.Random(52)
        if self.name == "Christmas":
            for _ in range(50):
                speed = rng.uniform(.55, 1.95)
                x = (rng.random()*w + 6*math.sin(self.tick/15+speed)) % w
                y = (rng.random()*h + self.tick*speed) % h
                r = 1 if speed < 1.35 else 1.6
                self.create_oval(x-r,y-r,x+r,y+r, fill="#ecfcff", outline="", tags="motion")
        else:
            for x in range(240, w, 17):
                head = (rng.randrange(23) + self.tick // rng.choice((1,2,3))) % 22
                for j in range(8):
                    row = (head-j) % 22
                    if row * 16 > h:
                        continue
                    symbol = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[(row*31+x+self.tick//5)%36]
                    self.create_text(x, row*16, text=symbol, font=("Courier", 13, "bold"),
                                     fill=blend("#b7ffce", "#0b3b27", j/7), tags="motion")

