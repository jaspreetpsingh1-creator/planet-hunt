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
