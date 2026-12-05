"""Manim scenes for the vertical reel (1080x1920, 30 fps).
Render from reel/:  /opt/anim/bin/manim -qh --fps 30 -r 1080,1920 scenes.py Intro Funnel Fold LongPeriod
                    /opt/anim/bin/manim -qh --fps 30 -r 1080,1920 -t scenes.py TransitOverlay   (transparent)
Data comes from export_data.py (real TESS-SPOC light curves)."""
from manim import *
import numpy as np
import pandas as pd

config.frame_width, config.frame_height = 9, 16
config.background_color = "#000000"
FONT = "DejaVu Sans"
WARM = "#ffb36b"   # star orange
SOFT = "#9a9a9a"
DATA = "#e8e8e8"
MODEL = "#ff8c3a"


def T(s, size=40, color=WHITE, weight=NORMAL):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight)


class Intro(Scene):
    def construct(self):
        a = T("I searched", 44, SOFT)
        n = T("42,661 stars", 96, WHITE, BOLD)
        b = T("with NASA's TESS satellite", 40, SOFT)
        g1 = VGroup(a, n, b).arrange(DOWN, buff=0.35).shift(UP * 1.0)
        self.play(FadeIn(a, shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(n, scale=0.9), run_time=0.8)
        self.play(FadeIn(b, shift=UP * 0.2), run_time=0.6)
        self.wait(0.9)

        c = T("and found", 44, SOFT)
        d = T("25 new exoplanet", 76, WARM, BOLD)
        e = T("candidates", 76, WARM, BOLD)
        g2 = VGroup(c, d, e).arrange(DOWN, buff=0.3).shift(UP * 1.0)
        self.play(FadeOut(g1, shift=UP * 0.4), run_time=0.5)
        self.play(FadeIn(c, shift=UP * 0.2), run_time=0.5)
        self.play(LaggedStart(FadeIn(d, scale=0.9), FadeIn(e, scale=0.9), lag_ratio=0.3), run_time=1.0)
        self.wait(1.0)

        f = T("...and wrote a paper about them", 40, WHITE)
        page = ImageMobject("data/paper_p1-1.png").set_height(9.2)
        page.add(SurroundingRectangle(page, buff=0, color="#444444", stroke_width=2))
        self.play(g2.animate.scale(0.55).to_edge(UP, buff=1.0), run_time=0.7)
        f.next_to(g2, DOWN, buff=0.45)
        page.next_to(f, DOWN, buff=0.5)
        self.play(FadeIn(f, shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(page, shift=UP * 1.2), run_time=1.0)
        self.play(page.animate.shift(UP * 0.25).scale(1.03), run_time=2.2, rate_func=linear)
        self.wait(0.3)
        self.play(FadeOut(Group(g2, f, page)), run_time=0.5)


class Funnel(Scene):
    def construct(self):
        head = T("How do you find 25?", 56, WHITE, BOLD).to_edge(UP, buff=1.6)
        self.play(FadeIn(head, shift=DOWN * 0.2), run_time=0.6)
        steps = [(4044338, "stars with TESS light curves"),
                 (80228, "near the ecliptic poles, 12+ sectors"),
                 (42661, "dwarf stars searched"),
                 (3549, "strong signals"),
                 (25, "candidates")]
        rows = VGroup()
        maxw = 7.6
        for i, (v, lab) in enumerate(steps):
            w = max(maxw * (np.log10(v) / np.log10(steps[0][0])) ** 1.6, 0.9)
            col = WARM if i == len(steps) - 1 else interpolate_color(ManimColor("#3b3b3b"), ManimColor("#8a8a8a"), i / 3)
            bar = RoundedRectangle(width=w, height=0.95, corner_radius=0.12, fill_color=col, fill_opacity=1, stroke_width=0)
            num = T(f"{v:,}", 46, BLACK if i == len(steps) - 1 else WHITE, BOLD).move_to(bar)
            cap = T(lab, 30, WARM if i == len(steps) - 1 else SOFT).next_to(bar, DOWN, buff=0.18)
            rows.add(VGroup(bar, num, cap))
        rows.arrange(DOWN, buff=0.55).next_to(head, DOWN, buff=1.0)
        for i, r in enumerate(rows):
            self.play(GrowFromCenter(r[0]), FadeIn(r[1]), FadeIn(r[2], shift=UP * 0.1), run_time=0.55)
            self.wait(0.35 if i < len(rows) - 1 else 0.1)
        note = T("every other signal was ruled out:\nstar spots, eclipsing binaries, blends, glitches",
                 26, SOFT).next_to(rows, DOWN, buff=0.7)
        self.play(Indicate(rows[-1][0], color=WHITE, scale_factor=1.08), FadeIn(note), run_time=0.9)
        self.wait(1.6)
        self.play(FadeOut(VGroup(head, rows, note)), run_time=0.5)


class TransitOverlay(Scene):
    """Light curve drawn in sync with the Blender transit (300 frames). Rendered with a transparent background."""
    def construct(self):
        self.camera.background_opacity = 0
        lc = pd.read_csv("data/blender_lc.csv")
        top = T("When a planet passes in front\nof its star, the star dims slightly", 34, WHITE).to_edge(UP, buff=1.0)
        ax = Axes(x_range=[1, 300, 100], y_range=[0.986, 1.003, 0.005], x_length=7.4, y_length=2.4, tips=False,
                  axis_config=dict(stroke_color="#bbbbbb", stroke_width=2, include_ticks=False)).to_edge(DOWN, buff=1.5)
        ylab = T("brightness", 24, "#cccccc").rotate(PI / 2).next_to(ax, LEFT, buff=0.15)
        xlab = T("time", 24, "#cccccc").next_to(ax, DOWN, buff=0.15)
        bg = RoundedRectangle(width=8.4, height=3.6, corner_radius=0.2, fill_color=BLACK, fill_opacity=0.55,
                              stroke_width=0).move_to(VGroup(ax, xlab))
        tr = ValueTracker(1)
        f, y = lc.frame.to_numpy(), lc.flux.to_numpy()
        curve = always_redraw(lambda: ax.plot_line_graph(f[:max(int(tr.get_value()), 2)], y[:max(int(tr.get_value()), 2)],
                                                          add_vertex_dots=False, line_color=WARM, stroke_width=5))
        dot = always_redraw(lambda: Dot(ax.c2p(f[int(tr.get_value()) - 1], y[int(tr.get_value()) - 1]), radius=0.08, color=WHITE))
        dip = T("~1%", 30, WARM, BOLD)
        self.add(bg, ax, ylab, xlab, curve, dot)
        self.play(FadeIn(top), tr.animate.set_value(30), run_time=1.0, rate_func=linear)
        self.play(tr.animate.set_value(150), run_time=4.0, rate_func=linear)
        dip.move_to(ax.c2p(150, 0.9945))
        self.play(tr.animate.set_value(300), FadeIn(dip), run_time=5.0, rate_func=linear)


class Fold(Scene):
    def construct(self):
        raw = pd.read_csv("data/fold_raw.csv"); b = pd.read_csv("data/fold_binned.csv"); m = pd.read_csv("data/fold_model.csv")
        title = T("TIC 38680704", 56, WHITE, BOLD).to_edge(UP, buff=1.6)
        sub = T("real TESS data · one of my 25 candidates", 28, SOFT).next_to(title, DOWN, buff=0.25)
        ax = Axes(x_range=[-15, 15, 5], y_range=[-900, 500, 300], x_length=7.6, y_length=6.0, tips=False,
                  axis_config=dict(stroke_color="#888888", stroke_width=2, include_ticks=False)).shift(UP * 0.2)
        xl = T("hours from mid-transit", 26, SOFT).next_to(ax, DOWN, buff=0.25)
        yl = T("brightness change (ppm)", 26, SOFT).rotate(PI / 2).next_to(ax, LEFT, buff=0.2)
        zero = DashedLine(ax.c2p(-15, 0), ax.c2p(15, 0), color="#444444", stroke_width=2)
        rr = raw[(raw.y > -900) & (raw.y < 500)].iloc[:700]
        cloud = VGroup(*[Dot(ax.c2p(x, y), radius=0.02, color="#3c3c3c") for x, y in zip(rr.x, rr.y)])
        bins = VGroup(*[Dot(ax.c2p(x, y), radius=0.075, color=DATA) for x, y in zip(b.x, b.y)])
        model = ax.plot_line_graph(m.x, m.y, add_vertex_dots=False, line_color=MODEL, stroke_width=6)
        self.play(FadeIn(title, shift=DOWN * 0.2), FadeIn(sub), run_time=0.7)
        self.play(Create(ax), FadeIn(xl), FadeIn(yl), FadeIn(zero), run_time=0.8)
        c1 = T("31 transits, every 26.17 days,\nstacked on top of each other", 30, WHITE).next_to(ax, DOWN, buff=1.0)
        self.play(FadeIn(cloud, lag_ratio=0.002), FadeIn(c1), run_time=1.6)
        self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in bins], lag_ratio=0.04), run_time=1.8)
        self.play(Create(model), run_time=1.4)
        c2 = T("a dip of 0.04% — a planet about\n3 times the size of Earth (if real)", 30, WARM).move_to(c1)
        self.play(FadeTransform(c1, c2), run_time=0.7)
        self.wait(2.0)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)


class LongPeriod(Scene):
    def construct(self):
        d = pd.read_csv("data/tic141423461.csv")
        title = T("TIC 141423461", 56, WHITE, BOLD).to_edge(UP, buff=1.6)
        sub = T("caught crossing its star three times", 30, SOFT).next_to(title, DOWN, buff=0.25)
        self.play(FadeIn(title, shift=DOWN * 0.2), FadeIn(sub), run_time=0.7)
        dates = ["Nov 2018", "Sep 2020", "Mar 2021"]
        panels = VGroup()
        for k in range(3):
            e = d[d.event == k]
            ax = Axes(x_range=[-28, 28, 14], y_range=[-2.2, 0.8, 1], x_length=7.4, y_length=2.3, tips=False,
                      axis_config=dict(stroke_color="#777777", stroke_width=2, include_ticks=False))
            dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.035, color=DATA) for x, y in zip(e.h, e.y)])
            lab = T(dates[k], 26, WARM).next_to(ax, UP, buff=0.05).align_to(ax, LEFT)
            panels.add(VGroup(ax, dots, lab))
        panels.arrange(DOWN, buff=0.55).next_to(sub, DOWN, buff=0.7)
        for p in panels:
            self.play(Create(p[0]), FadeIn(p[2]), run_time=0.35)
            self.play(LaggedStart(*[FadeIn(q) for q in p[1]], lag_ratio=0.004), run_time=1.0)
        res = VGroup(T("same depth, same shape:", 32, WHITE),
                     T("one orbit every 169.84 days", 38, WARM, BOLD)).arrange(DOWN, buff=0.2).next_to(panels, DOWN, buff=0.6)
        self.play(FadeIn(res[0]), run_time=0.5)
        self.play(FadeIn(res[1], scale=0.9), run_time=0.7)
        self.wait(2.5)
        self.play(FadeOut(Group(title, sub, panels, res)), run_time=0.6)
