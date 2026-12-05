"""Short, punchy cut of the reel (~22 s). Caption overlays are rendered transparent and composited on the
Blender footage by viral_assemble.sh. Render from reel/:
  /opt/anim/bin/manim -qh --fps 30 -r 1080,1920 -t viral.py CapA CapB CapD CapF
  /opt/anim/bin/manim -qh --fps 30 -r 1080,1920 viral.py Numbers ThreeDips End"""
from pathlib import Path
from manim import *
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

config.frame_width, config.frame_height = 9, 16
config.background_color = "#000000"
FONT = "Montserrat"
WARM = "#ffb36b"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
EDIR = Path("data/emoji"); EDIR.mkdir(parents=True, exist_ok=True)
POP = dict(rate_func=rate_functions.ease_out_back)


def emoji(ch, h=0.9):
    p = EDIR / f"{ord(ch[0]):x}.png"
    if not p.exists():
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
        im.crop(im.getbbox()).save(p)
    return ImageMobject(str(p)).set_height(h)


def cap(s, size=64, color=WHITE, weight=HEAVY):
    t = Text(s, font=FONT, font_size=size, color=color, weight=weight, line_spacing=0.9)
    t.set_stroke(BLACK, max(6, size / 6), background=True)
    return t


def fit(g, w=8.0):
    return g.scale_to_fit_width(w) if g.width > w else g


def line(s, e=None, size=64, color=WHITE, eh=None):
    t = cap(s, size, color)
    if e is None:
        return fit(Group(t))
    em = emoji(e, eh or (t.height * 1.05 if "\n" not in s else size / 70))
    return fit(Group(t, em).arrange(RIGHT, buff=0.22))


class Timed(Scene):
    DUR = 3.0

    def finish(self):
        rest = self.DUR - self.time
        if rest > 1e-3:
            self.wait(rest)


class CapA(Timed):  # over transit frames 121-195 (2.5 s)
    DUR = 2.5

    def construct(self):
        self.camera.background_opacity = 0
        a = line("I found 25 possible\nnew planets", "🪐", 64)
        b = line("...as a weekend project", "😆", 46, WARM)
        Group(a, b).arrange(DOWN, buff=0.3).move_to(UP * 6.0)
        self.play(FadeIn(a, scale=0.6, **POP), run_time=0.35)
        self.wait(0.75)
        self.play(FadeIn(b, scale=0.6, **POP), run_time=0.35)
        self.finish()


class CapB(Timed):  # over transit frames 196-255 (2.0 s)
    DUR = 2.0

    def construct(self):
        self.camera.background_opacity = 0
        a = line("No telescope.", "🔭", 66)
        b = line("Just free NASA data + code", "💻", 50, WARM)
        Group(a, b).arrange(DOWN, buff=0.35).move_to(UP * 6.0)
        self.play(FadeIn(a, scale=0.6, **POP), run_time=0.3)
        self.wait(0.5)
        self.play(FadeIn(b, scale=0.6, **POP), run_time=0.3)
        self.finish()


class Numbers(Timed):  # 4.0 s on black
    DUR = 4.0

    def construct(self):
        beats = [("42,661", "stars searched", "⭐"), ("3,549", "weird signals", "📉"), ("25", "survived", "🎯")]
        prev = None
        for i, (n, lab, e) in enumerate(beats):
            big = cap(n, 150 if i < 2 else 220, WARM if i == 2 else WHITE)
            sub = line(lab, e, 54)
            g = Group(big, sub).arrange(DOWN, buff=0.35)
            if prev is not None:
                self.play(FadeOut(prev, shift=UP * 0.6, run_time=0.15), FadeIn(g, scale=0.5, **POP, run_time=0.3))
            else:
                self.play(FadeIn(g, scale=0.5, **POP), run_time=0.3)
            self.wait(0.95 if i < 2 else 1.6)
            prev = g
        self.finish()


class CapD(Timed):  # over transit frames 1-120 (4.0 s): planet enters, the light dips
    DUR = 4.0

    def construct(self):
        self.camera.background_opacity = 0
        lc = pd.read_csv("data/blender_lc.csv").iloc[:120]
        f, y = lc.frame.to_numpy(), lc.flux.to_numpy()
        ax = Axes(x_range=[1, 120, 60], y_range=[0.987, 1.002, 0.01], x_length=7.0, y_length=2.0, tips=False,
                  axis_config=dict(stroke_opacity=0)).move_to(DOWN * 3.9)
        tr = ValueTracker(2)
        curve = always_redraw(lambda: ax.plot_line_graph(f[:int(tr.get_value())], y[:int(tr.get_value())],
                                                          add_vertex_dots=False, line_color=WARM, stroke_width=9))
        dot = always_redraw(lambda: Dot(ax.c2p(f[int(tr.get_value()) - 1], y[int(tr.get_value()) - 1]), radius=0.13,
                                        color=WHITE))
        a = line("See this tiny dip?", "👇", 62)
        b = fit(cap("= a planet passing in front of its star", 46, WARM))
        Group(a, b).arrange(DOWN, buff=0.3).move_to(UP * 6.0)
        lbl = cap("star brightness", 30).next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        pill = RoundedRectangle(width=7.9, height=3.3, corner_radius=0.3, fill_color=BLACK, fill_opacity=0.6,
                                stroke_width=0).move_to(Group(ax, lbl))
        self.add(pill, curve, dot, lbl)
        self.play(FadeIn(a, scale=0.6, **POP), tr.animate.set_value(30), run_time=1.0, rate_func=linear)
        self.play(FadeIn(b, scale=0.6, **POP), tr.animate.set_value(45), run_time=0.5, rate_func=linear)
        self.play(tr.animate.set_value(120), run_time=2.5, rate_func=linear)
        self.finish()


class ThreeDips(Timed):  # 3.5 s on black: the three real transits of TIC 141423461
    DUR = 3.5

    def construct(self):
        d = pd.read_csv("data/tic141423461.csv")
        top = line("One of them only shows up\nevery 170 days", "👀", 56).move_to(UP * 5.4)
        self.play(FadeIn(top, scale=0.6, **POP), run_time=0.3)
        panels = Group()
        for k, lab in enumerate(["2018", "2020", "2021"]):
            e = d[d.event == k]
            ax = Axes(x_range=[-28, 28, 14], y_range=[-2.2, 0.8, 1], x_length=7.4, y_length=2.2, tips=False,
                      axis_config=dict(stroke_opacity=0))
            dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.06, color=WHITE) for x, y in zip(e.h, e.y)])
            panels.add(Group(dots, cap(lab, 40, WARM).move_to(ax.c2p(-24, 0.55))))
        panels.arrange(DOWN, buff=0.5).move_to(DOWN * 1.6)
        for p in panels:
            self.play(FadeIn(p, shift=RIGHT * 0.4), run_time=0.25)
            self.wait(0.45)
        self.finish()


class CapF(Timed):  # over the planet render (4.0 s)
    DUR = 4.0

    def construct(self):
        self.camera.background_opacity = 0
        a = line("...and it might be\nbigger than Jupiter", "🤯", 64).move_to(UP * 5.7)
        note = Text("artist's impression", font=FONT, font_size=26, color="#bbbbbb").move_to(DOWN * 6.3)
        self.play(FadeIn(a, scale=0.6, **POP), FadeIn(note), run_time=0.35)
        self.finish()


class End(Timed):  # 2.5 s
    DUR = 2.5

    def construct(self):
        a = fit(cap("None are confirmed yet.", 58))
        b = line("Follow for part 2", "👀", 66, WARM)
        g = Group(a, b).arrange(DOWN, buff=0.5)
        self.play(FadeIn(a, scale=0.6, **POP), run_time=0.3)
        self.wait(0.4)
        self.play(FadeIn(b, scale=0.6, **POP), run_time=0.3)
        self.finish()
