"""Text-free scenes for editing in an app. Render from reel/:
  /opt/anim/bin/manim -qh --fps 30 -r 1080,1920 -t clean.py CleanCurve   (transparent, 10 s, syncs with the transit)
  /opt/anim/bin/manim -qh --fps 30 -r 1080,1920 clean.py CleanDips"""
from manim import *
import pandas as pd

config.frame_width, config.frame_height = 9, 16
WARM = "#ffb36b"


class CleanCurve(Scene):
    """Brightness curve that draws in sync with the 300-frame Blender transit; overlay it on transit.mp4."""
    def construct(self):
        self.camera.background_opacity = 0
        lc = pd.read_csv("data/blender_lc.csv"); f, y = lc.frame.to_numpy(), lc.flux.to_numpy()
        ax = Axes(x_range=[1, 300, 100], y_range=[0.987, 1.002, 0.01], x_length=7.2, y_length=2.2, tips=False,
                  axis_config=dict(stroke_opacity=0)).move_to(DOWN * 3.9)
        pill = RoundedRectangle(width=7.9, height=2.9, corner_radius=0.3, fill_color=BLACK, fill_opacity=0.55,
                                stroke_width=0).move_to(ax)
        tr = ValueTracker(2)
        curve = always_redraw(lambda: ax.plot_line_graph(f[:int(tr.get_value())], y[:int(tr.get_value())],
                                                          add_vertex_dots=False, line_color=WARM, stroke_width=9))
        dot = always_redraw(lambda: Dot(ax.c2p(f[int(tr.get_value()) - 1], y[int(tr.get_value()) - 1]),
                                        radius=0.13, color=WHITE))
        self.add(pill, curve, dot)
        self.play(tr.animate.set_value(300), run_time=10, rate_func=linear)


class CleanDips(Scene):
    """The three real TESS transits of TIC 141423461 (2018, 2020, 2021) appearing one by one."""
    def construct(self):
        d = pd.read_csv("data/tic141423461.csv")
        panels = VGroup()
        for k in range(3):
            e = d[d.event == k]
            ax = Axes(x_range=[-28, 28, 14], y_range=[-2.2, 0.8, 1], x_length=7.6, y_length=2.6, tips=False,
                      axis_config=dict(stroke_opacity=0))
            panels.add(VGroup(*[Dot(ax.c2p(x, y), radius=0.06, color=WHITE) for x, y in zip(e.h, e.y)]))
        panels.arrange(DOWN, buff=0.9)
        for p in panels:
            self.play(LaggedStart(*[FadeIn(q) for q in p], lag_ratio=0.004), run_time=0.9)
            self.wait(0.4)
        self.wait(1.5)


class LabelledDips(Scene):
    """The three real TESS transits of TIC 141423461 with dates, axes, and the gaps between them."""
    def construct(self):
        F = "Montserrat"
        d = pd.read_csv("data/tic141423461.csv")
        title = Text("TIC 141423461", font=F, font_size=54, weight=BOLD).to_edge(UP, buff=1.25)
        sub = Text("Real NASA TESS data", font=F, font_size=30, color="#bbbbbb").next_to(title, DOWN, buff=0.2)
        dates = ["5 Nov 2018", "15 Sep 2020", "3 Mar 2021"]
        gaps = ["679 days later (4 orbits)", "170 days later (1 orbit)"]
        panels = []
        for k in range(3):
            e = d[d.event == k]
            ax = Axes(x_range=[-24, 24, 12], y_range=[-2.0, 0.6, 1.0], x_length=7.0, y_length=2.0, tips=False,
                      axis_config=dict(stroke_opacity=0, include_ticks=False))
            e = e[(e.h > -24) & (e.h < 24)]
            dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.045, color=WHITE) for x, y in zip(e.h, e.y)])
            date = Text(dates[k], font=F, font_size=30, color=WARM, weight=BOLD).next_to(ax, UP, buff=0.12).align_to(ax, LEFT)
            G = "#777777"
            frame = VGroup(Line(ax.c2p(-24, -2.0), ax.c2p(24, -2.0), color=G, stroke_width=2),
                           Line(ax.c2p(-24, -2.0), ax.c2p(-24, 0.6), color=G, stroke_width=2),
                           DashedLine(ax.c2p(-24, 0), ax.c2p(24, 0), color="#3a3a3a", stroke_width=2, dash_length=0.08))
            ticks = VGroup(*[Line(ax.c2p(-24, v), ax.c2p(-23.2, v), color=G, stroke_width=2) for v in (0, -1)],
                           *[Line(ax.c2p(h, -2.0), ax.c2p(h, -1.88), color=G, stroke_width=2) for h in (-24, -12, 0, 12, 24)])
            yl = VGroup(Text("0%", font=F, font_size=20, color="#aaaaaa").next_to(ax.c2p(-24, 0), LEFT, buff=0.12),
                        Text("-1%", font=F, font_size=20, color="#aaaaaa").next_to(ax.c2p(-24, -1), LEFT, buff=0.12))
            if k == 2:
                yl.add(*[Text(f"{h:+d}" if h else "0", font=F, font_size=20, color="#aaaaaa").next_to(ax.c2p(h, -2.0), DOWN, buff=0.1)
                         for h in (-24, -12, 0, 12, 24)])
            ax = VGroup(ax, frame)
            panels.append(VGroup(ax, ticks, yl, date, dots))
        col = VGroup(*panels).arrange(DOWN, buff=1.05).next_to(sub, DOWN, buff=0.9).shift(RIGHT * 0.25)
        x0 = col[0][0][0].get_left()[0]
        for p in col[1:]:
            p.shift(RIGHT * (x0 - p[0][0].get_left()[0]))
        xl = Text("hours from middle of transit", font=F, font_size=24, color="#aaaaaa").next_to(col[2], DOWN, buff=0.15)
        yl = Text("brightness", font=F, font_size=24, color="#aaaaaa").rotate(PI / 2).next_to(col, LEFT, buff=0.1)
        gap_txt = []
        for k in range(2):
            mid = (col[k].get_bottom() + col[k + 1][3].get_top()) / 2
            gap_txt.append(Text(gaps[k], font=F, font_size=24, color="#dddddd", slant=ITALIC).move_to(mid))
        per = Text("One orbit every 169.84 days", font=F, font_size=38, color=WARM, weight=BOLD).next_to(xl, DOWN, buff=0.55)
        dep = Text("1.3% dip", font=F, font_size=22, color=WARM).move_to(col[0][0][0].c2p(9, -1.35))

        self.play(FadeIn(title, shift=DOWN * 0.2), FadeIn(sub), run_time=0.6)
        self.play(FadeIn(yl), run_time=0.2)
        for k, p in enumerate(col):
            if k:
                self.play(FadeIn(gap_txt[k - 1]), run_time=0.35)
            self.play(Create(p[0]), FadeIn(p[1]), FadeIn(p[2]), FadeIn(p[3]), run_time=0.35)
            if k == 2:
                self.play(FadeIn(xl), run_time=0.2)
            self.play(LaggedStart(*[FadeIn(q) for q in p[4]], lag_ratio=0.004), run_time=0.8)
            if k == 0:
                self.play(FadeIn(dep), run_time=0.3)
        self.play(FadeIn(per, scale=0.9), run_time=0.6)
        self.wait(2.2)
