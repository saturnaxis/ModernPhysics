"""PHYS 321 Chapter 4: classical radiative orbital instability.
Render in Colab with Manim Community v0.22.1.
Adiabatic circular-orbit approximation, fixed proton, nonrelativistic Larmor radiation.
Angular motion is deliberately slowed relative to radial decay for visibility.
The initial radius is the Bohr radius; stop at r/r0 = 0.1, not at the singularity.
"""
from manim import *
import numpy as np
from scipy.constants import elementary_charge as e, epsilon_0, electron_mass as m, c, physical_constants


a0 = physical_constants['Bohr radius'][0]
kappa = e**2 / (4 * np.pi * epsilon_0)
A = 4 * kappa**2 / (3 * m**2 * c**3)
t_c = a0**3 / (3 * A)  # Integrate dr/dt = -A/r**2: r**3 = a0**3 - 3*A*t.
U_STOP = 0.999


def radius_fraction(u):
    return np.cbrt(1 - np.clip(u, 0, U_STOP))


class ClassicalAtomicCollapse(Scene):
    def construct(self):
        self.camera.background_color = '#0B1727'
        blue, gold, white, muted = '#5AB6F8', '#F7CA71', '#F4F8FF', '#B6C9DB'
        center = np.array([-3.25, -0.15, 0.0])
        R = 2.35
        u = ValueTracker(0)
        title = Text('Classical atomic instability', font_size=40, color=white).to_edge(UP)
        note = Text('Illustrative motion; stops at 10% of initial radius', font_size=22, color=muted).to_edge(DOWN)
        proton = Dot(center, radius=0.12, color=gold)
        initial = Circle(radius=R, color=muted, stroke_opacity=0.35).move_to(center)
        # Fixed particle key above the entire orbital region; no label lies in the spiral.
        proton_key = VGroup(Dot(radius=0.055, color=gold), MathTex('p^+', color=gold).scale(0.65)).arrange(RIGHT, buff=0.12)
        electron_key = VGroup(Dot(radius=0.055, color=blue), MathTex('e^-', color=blue).scale(0.65)).arrange(RIGHT, buff=0.12)
        particle_key = VGroup(proton_key, electron_key).arrange(RIGHT, buff=0.36)
        particle_key.scale(min(1, 0.26 / particle_key.height)).move_to([center[0], 2.62, 0])
        orbit = always_redraw(lambda: Circle(radius=R * radius_fraction(u.get_value()), color=blue, stroke_width=2).move_to(center))
        def position():
            q = u.get_value()
            theta = TAU * 5 * (1 - np.sqrt(1-q))
            return center + R * radius_fraction(q) * np.array([np.cos(theta), np.sin(theta), 0])
        electron = always_redraw(lambda: Dot(position(), radius=0.075, color=blue))
        trail = TracedPath(electron.get_center, stroke_color=blue, stroke_width=2, dissipating_time=1.8)
        equations = VGroup(MathTex(r'E=-\frac{\kappa}{2r}'), MathTex(r'P=\frac{2\kappa^3}{3m_e^2c^3r^4}'), MathTex(r'\frac{dE}{dt}=-P'), MathTex(r'r(t)=r_0\left(1-\frac{t}{t_c}\right)^{1/3}')).arrange(DOWN, buff=0.23).scale(0.85)
        equations.scale(min(1, 3.05 / equations.height, 5.5 / equations.width)).move_to([3.0, 1.0, 0])
        equations.set_color(white)
        time_label = MathTex(r't/t_c=', color=white).scale(0.8).move_to([1.8,-1.05,0])
        time_value = always_redraw(lambda: DecimalNumber(u.get_value(), num_decimal_places=3, color=white).scale(0.8).next_to(time_label, RIGHT))
        radius_label = MathTex(r'r/r_0=', color=white).scale(0.8).next_to(time_label, DOWN, buff=0.30, aligned_edge=LEFT)
        radius_value = always_redraw(lambda: DecimalNumber(radius_fraction(u.get_value()), num_decimal_places=3, color=blue).scale(0.8).next_to(radius_label, RIGHT))
        lifetime = MathTex(r'r_0=a_0,\quad t_c\approx %.2f\times10^{-11}\,\mathrm{s}' % (t_c*1e11), color=gold).scale(0.8)
        lifetime.scale(min(1, 5.5 / lifetime.width)).move_to([3,-2.45,0])
        # Reserve separate vertical bands for the title, equations, readouts and footer.
        assert title.get_bottom()[1] - equations.get_top()[1] > 0.15
        assert title.get_bottom()[1] - particle_key.get_top()[1] > 0.15
        # The full path, trail and electron are confined to the initial disk plus dot radius.
        assert particle_key.get_bottom()[1] - (initial.get_top()[1] + 0.075) > 0.12
        assert particle_key.get_right()[0] < equations.get_left()[0] - 0.15
        assert equations.get_bottom()[1] - max(time_label.get_top()[1], time_value.get_top()[1]) > 0.15
        assert min(radius_label.get_bottom()[1], radius_value.get_bottom()[1]) - lifetime.get_top()[1] > 0.15
        assert lifetime.get_bottom()[1] - note.get_top()[1] > 0.10
        self.add(title, note, initial, orbit, proton, particle_key, trail, electron)
        self.play(Write(equations), FadeIn(time_label), FadeIn(radius_label), FadeIn(time_value), FadeIn(radius_value), FadeIn(lifetime), run_time=3)
        self.wait(1)
        self.play(u.animate.set_value(U_STOP), run_time=16, rate_func=linear)
        self.wait(1)
        conclusion = Text('The classical model has no stable atomic orbit.', font_size=30, color=gold).move_to([0,-3.05,0])
        self.play(ReplacementTransform(note, conclusion))
        self.wait(3)
