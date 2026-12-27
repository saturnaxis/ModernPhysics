"""Bremsstrahlung and x-ray production animation for PHYS 321.

Compatible with Manim Community v0.22.1 (Google Colab).

Fixes: prevent labels from overlapping; preserve header contrast; enlarge scattering clearance and electron marker.
Render using:
    manim -qm -v INFO XRayBremsstrahlung_revised.py XRayBremsstrahlung

This revision uses generated photorealistic background images for the tube and
anode close-up, and it numerically integrates a relativistic momentum form of a
classical Coulomb-scattering trajectory for the microscopic bremsstrahlung scene.
The emission is represented by a prescribed 12-keV kinetic-energy loss while
maintaining the instantaneous momentum direction. This ignores quantum emission
and photon recoil, so the path is illustrative, not a full quantum calculation.

v1.2.06.02: offline candidate revision uses scaled state integration and a fixed emission delay. Published video remains the original.
"""

from manim import *
import numpy as np
from pathlib import Path
from scipy.constants import h, c, e, m_e, epsilon_0

BG = "#091323"
WHITE_TEXT = "#EAF4FF"
MUTED = "#B3C9DA"
CYAN = "#66D3FA"
GOLD = "#F1C35B"
X_RAY = "#F9B851"
X_RAY_SECOND = "#F8DE8B"
HEAT = "#F68155"
TUNGSTEN = "#C29B76"
COPPER = "#C89162"
NUCLEUS = "#B75D42"
GLASS_BLUE = "#8ED2E8"
Z_W = 74.0
VOLTAGE_KV = 35.0
PHOTON_KEV = 12.0
FINAL_KEV = 23.0
MIN_WAVELENGTH_NM = h * c / (e * VOLTAGE_KV * 1.0e3) * 1.0e9
SCRIPT_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path(".")
TUBE_BG_PATH = SCRIPT_DIR / "XRayTubeBackground.png"
TARGET_BG_PATH = SCRIPT_DIR / "XRayTargetCloseup.png"
SOFTENING_M = 2.0e-14
MICRO_X_SCALE = 8.0e10
MICRO_Y_SCALE = 8.0e10
SCATTERING_IMPACT_PARAMETER_M = 8.5e-12
SCATTERED_ELECTRON_RADIUS = 0.105
NUCLEUS_DRAWING_RADIUS = 0.34
MICRO_Y_OFFSET = 0.05
TARGET_BOX_CENTER = np.array([2.45, 0.15, 0.0])
TARGET_BOX_SIZE = np.array([1.7, 1.4, 0.0])


def label(message, font_size=24, color=WHITE_TEXT, max_width=12.5, weight="NORMAL"):
    obj = Text(message, font="DejaVu Sans", font_size=font_size, color=color, weight=weight)
    if obj.width > max_width:
        obj.scale_to_fit_width(max_width)
    return obj


def math_label(message, font_size=34, color=WHITE_TEXT):
    return MathTex(message, font_size=font_size, color=color)


def electron(point, radius=0.085):
    core = Dot(point=point, radius=radius, color=CYAN)
    halo = Circle(radius=radius * 1.95, stroke_width=0, fill_color=CYAN, fill_opacity=0.16).move_to(point)
    return VGroup(halo, core).set_z_index(8)


def photon_packet(start, end, color=X_RAY, amplitude=0.070, cycles=8, width=3.0):
    a = np.asarray(start, dtype=float)
    b = np.asarray(end, dtype=float)
    direction = b - a
    direction[2] = 0.0
    length = np.linalg.norm(direction)
    tangent = direction / length
    normal = np.array([-tangent[1], tangent[0], 0.0])
    t = np.linspace(0.0, 1.0, 180)
    envelope = np.sin(np.pi * t) ** 0.72
    points = [a + s * direction + normal * amplitude * envelope[i] * np.sin(2.0 * np.pi * cycles * s) for i, s in enumerate(t)]
    wave = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=0.96)
    wave.set_points_smoothly(points)
    return wave


def background_image(path, width=13.85, opacity=1.0):
    img = ImageMobject(str(path))
    img.scale_to_fit_width(width)
    img.set_opacity(opacity)
    return img


def callout(text, anchor, location, color=WHITE_TEXT, line_color=MUTED, font_size=20, max_width=2.6):
    txt = label(text, font_size, color, max_width=max_width)
    txt.move_to(location)
    line = Arrow(start=txt.get_edge_center(DOWN if location[1] > anchor[1] else UP), end=anchor, buff=0.08, stroke_color=line_color, stroke_width=2.5, tip_length=0.14, max_tip_length_to_length_ratio=0.18)
    return VGroup(txt, line)


def tube_callouts():
    filament = callout("Heated filament", np.array([-2.65, 0.20, 0.0]), np.array([-3.55, 2.10, 0.0]), color=GOLD, line_color=GOLD, font_size=22, max_width=2.9)
    target = callout("Tungsten target", np.array([2.20, 0.20, 0.0]), np.array([2.25, 2.10, 0.0]), color=GOLD, line_color=GOLD, font_size=22, max_width=3.1)
    cathode = callout("Cathode (-)", np.array([-4.65, 0.16, 0.0]), np.array([-4.70, -2.02, 0.0]), font_size=20, max_width=2.2)
    anode = callout("Anode (+)", np.array([4.75, 0.13, 0.0]), np.array([4.95, -2.00, 0.0]), font_size=20, max_width=2.0)
    voltage = label("Accelerating potential: 35 kV", 22, WHITE_TEXT, max_width=4.2).move_to([0.0, -2.45, 0.0])
    return VGroup(filament, target, cathode, anode, voltage)


def fit_background_group(img):
    shade = Rectangle(width=14.3, height=8.1, stroke_width=0, fill_color=BLACK, fill_opacity=0.12)
    return Group(img, shade).set_z_index(-10)


def fallback_tube_shape():
    glass = RoundedRectangle(width=11.5, height=3.2, corner_radius=1.0, stroke_color=GLASS_BLUE, stroke_width=3.0, fill_color="#1E4965", fill_opacity=0.15).move_to([0, 0.10, 0])
    filament = VGroup(Line([-5.2, 0.35, 0], [-3.5, 0.35, 0], stroke_color="#B0BBC6", stroke_width=7), Line([-5.2, -0.20, 0], [-3.5, -0.20, 0], stroke_color="#B0BBC6", stroke_width=7), VMobject(stroke_color="#FF9C55", stroke_width=4.1).set_points_as_corners([np.array([-3.45 + i * 0.11, 0.08 + (0.21 if i % 2 else -0.21), 0]) for i in range(8)]))
    target = Polygon([2.45, 0.75, 0], [3.05, 0.50, 0], [2.80, -0.52, 0], [2.18, -0.28, 0], stroke_color="#E0CEB5", stroke_width=2.0, fill_color=TUNGSTEN, fill_opacity=1.0)
    support = Rectangle(width=2.60, height=0.58, fill_color="#758794", fill_opacity=1, stroke_color="#C3CCD3", stroke_width=1.4).move_to([4.35, 0.16, 0])
    return VGroup(glass, filament, target, support)


def tube_scene_background():
    return fit_background_group(background_image(TUBE_BG_PATH)) if TUBE_BG_PATH.exists() else fallback_tube_shape()


def target_closeup_background():
    return fit_background_group(background_image(TARGET_BG_PATH)) if TARGET_BG_PATH.exists() else fallback_tube_shape().scale(1.3)


def scene_point_from_micro(x_m, y_m):
    return np.array([MICRO_X_SCALE * x_m, MICRO_Y_SCALE * y_m + MICRO_Y_OFFSET, 0.0])


def integrated_scattering_paths():
    from bremsstrahlung_model import integrate
    result = integrate()
    incoming_points = [scene_point_from_micro(xv, yv) for xv, yv in result["incoming"][:2].T]
    outgoing_points = [scene_point_from_micro(xv, yv) for xv, yv in result["outgoing"][:2].T]
    incoming_path = VMobject(stroke_color=CYAN, stroke_width=4.0)
    incoming_path.set_points_smoothly(incoming_points)
    outgoing_path = VMobject(stroke_color=CYAN, stroke_width=4.0)
    outgoing_path.set_points_smoothly(outgoing_points)
    dashed_in = DashedVMobject(incoming_path.copy().set_stroke(opacity=0.55, width=2.4), num_dashes=34, dashed_ratio=0.58)
    dashed_out = DashedVMobject(outgoing_path.copy().set_stroke(opacity=0.55, width=2.4), num_dashes=34, dashed_ratio=0.58)
    emit_point = outgoing_points[0]
    nucleus_point = scene_point_from_micro(0.0, 0.0)
    incoming_end_angle = np.arctan2(incoming_points[-1][1] - incoming_points[-4][1], incoming_points[-1][0] - incoming_points[-4][0])
    outgoing_end_angle = np.arctan2(outgoing_points[-1][1] - outgoing_points[-4][1], outgoing_points[-1][0] - outgoing_points[-4][0])
    return incoming_path, outgoing_path, dashed_in, dashed_out, emit_point, nucleus_point, incoming_end_angle, outgoing_end_angle


def continuum_model(energy_kev):
    x = np.asarray(energy_kev, dtype=float) / VOLTAGE_KV
    values = np.sqrt(np.maximum(x, 0.0)) * np.maximum(1.0 - x, 0.0) ** 1.42 * np.exp(-0.24 * x)
    return values / 0.333


class XRayBremsstrahlung(Scene):
    def set_caption(self, title_text, footer_text, footer_color=MUTED):
        new_subtitle = label(title_text, 21, MUTED, max_width=12.8).move_to([0.0, 2.94, 0.0]).set_z_index(50)
        new_footer = label(footer_text, 21, footer_color, max_width=12.9).move_to([0.0, -3.42, 0.0]).set_z_index(50)
        if hasattr(self, "subtitle"):
            self.play(FadeOut(self.subtitle), FadeOut(self.footer), run_time=0.22)
        self.play(FadeIn(new_subtitle), FadeIn(new_footer), run_time=0.38)
        self.subtitle = new_subtitle
        self.footer = new_footer

    def add_top_title(self):
        self.title = label("Bremsstrahlung: How an X-Ray Tube Produces X-Rays", 34, WHITE_TEXT, max_width=13.1, weight="BOLD").move_to([0.0, 3.55, 0.0]).set_z_index(50)
        self.add(self.title)

    def make_microscopic_view(self):
        incoming_path, outgoing_path, dashed_in, dashed_out, emit_point, nucleus_point, incoming_angle, outgoing_angle = integrated_scattering_paths()
        nucleus_shell = Circle(radius=NUCLEUS_DRAWING_RADIUS, stroke_color="#F7C873", stroke_width=2.5, fill_color=NUCLEUS, fill_opacity=1.0).move_to(nucleus_point)
        nucleus_plus = MathTex(r"+", font_size=44, color=WHITE_TEXT).move_to(nucleus_point)
        field_rings = VGroup(*[Circle(radius=r, stroke_color=GOLD, stroke_width=1.4, stroke_opacity=o).move_to(nucleus_point) for r, o in [(0.85, 0.22), (1.28, 0.14), (1.75, 0.08)]])
        nucleus_label = label("Tungsten nucleus (Z = 74)", 21, WHITE_TEXT, max_width=3.9).move_to([0.00, -1.57, 0.0])
        incoming_label = label("Incoming electron", 21, CYAN, max_width=3.0).move_to([-3.80, 1.50, 0.0])
        outgoing_label = label("Outgoing electron", 21, CYAN, max_width=2.9).move_to([4.30, -1.68, 0.0])
        force_arrow = CurvedArrow(start_point=np.array([1.15, 0.95, 0.0]), end_point=nucleus_point + np.array([0.28, 0.22, 0.0]), angle=-0.55, color=GOLD, stroke_width=3.0)
        force_label = label("Attractive electric force", 20, GOLD, max_width=3.6).move_to([2.15, 1.25, 0.0])
        micro_electron = electron(incoming_path.get_start(), radius=SCATTERED_ELECTRON_RADIUS)
        # Avoid TracedPath updaters during FadeIn; the integrated dashed trajectories show the motion.
        photon_end = emit_point + np.array([2.80, 1.16, 0.0])
        photon = photon_packet(emit_point, photon_end, color=X_RAY, amplitude=0.085, cycles=9, width=3.6)
        before_energy = math_label(r"K_i = 35\,\mathrm{keV}", 32, CYAN).move_to([-3.80, 1.01, 0.0])
        photon_energy = math_label(r"E_\gamma = hf = 12\,\mathrm{keV}", 29, GOLD).move_to([4.64, 2.12, 0.0])
        after_energy = math_label(r"K_f = 23\,\mathrm{keV}", 32, CYAN).move_to([4.35, -2.42, 0.0])
        conservation = math_label(r"K_i = K_f + hf", 35, WHITE_TEXT).move_to([-3.63, -2.38, 0.0])
        return {"incoming_path": incoming_path, "outgoing_path": outgoing_path, "dashed_in": dashed_in, "dashed_out": dashed_out, "emit_point": emit_point, "nucleus_point": nucleus_point, "nucleus": VGroup(field_rings, nucleus_shell, nucleus_plus, nucleus_label), "incoming_label": incoming_label, "outgoing_label": outgoing_label, "force": VGroup(force_arrow, force_label), "electron": micro_electron, "photon": photon, "before_energy": before_energy, "photon_energy": photon_energy, "after_energy": after_energy, "conservation": conservation}

    def animate_tube_electrons(self, start_point=np.array([-2.85, 0.15, 0.0]), end_point=np.array([2.20, 0.16, 0.0]), count=6, runtime=2.0):
        trail = Line(start_point, end_point)
        bunch = VGroup(*[electron(start_point + np.array([0.0, 0.02 * (i - 0.5 * (count - 1)), 0.0]), radius=0.058) for i in range(count)])
        self.add(bunch)
        self.play(LaggedStart(*[MoveAlongPath(dot, trail, rate_func=linear) for dot in bunch], lag_ratio=0.15), run_time=runtime)
        self.play(FadeOut(bunch), Flash(end_point, color=X_RAY, flash_radius=0.34, line_length=0.18), run_time=0.35)

    def construct(self):
        self.camera.background_color = BG
        self.add_top_title()
        self.set_caption("Electrons are accelerated from the cathode toward a tungsten target", "A high voltage gives the electrons kinetic energy before they strike the target.")

        tube_bg = tube_scene_background()
        tube_bg.move_to([0.0, 0.08, 0.0])
        callouts = tube_callouts()
        self.play(FadeIn(tube_bg), run_time=1.3)
        self.play(FadeIn(callouts), run_time=0.7)
        self.animate_tube_electrons(count=6, runtime=2.4)
        x_rays = VGroup(photon_packet(np.array([2.20, 0.18, 0.0]), np.array([1.45, -2.55, 0.0]), color=X_RAY, cycles=8), photon_packet(np.array([2.20, 0.18, 0.0]), np.array([2.45, -2.70, 0.0]), color=X_RAY_SECOND, cycles=9), photon_packet(np.array([2.20, 0.18, 0.0]), np.array([3.40, -2.46, 0.0]), color=X_RAY, cycles=7))
        heat_glow = Circle(radius=0.32, stroke_width=0, fill_color=HEAT, fill_opacity=0.17).move_to([2.20, 0.18, 0.0])
        self.play(FadeIn(heat_glow), LaggedStart(*[Create(ray) for ray in x_rays], lag_ratio=0.18), run_time=2.4)
        self.set_caption("X-rays are emitted from the target region", "Only some of the electron energy leaves as x-rays; much of it heats the target.", GOLD)
        self.wait(0.8)

        highlight_box = RoundedRectangle(width=1.65, height=1.35, corner_radius=0.16, stroke_color=GOLD, stroke_width=3.0, fill_opacity=0.0).move_to(TARGET_BOX_CENTER)
        self.play(Create(highlight_box), run_time=0.55)
        self.set_caption("Now zoom into one small interaction near the target surface", "Near a tungsten nucleus, an electron can be strongly accelerated.")
        target_bg = target_closeup_background().move_to([0.0, 0.08, 0.0])
        self.play(FadeOut(callouts), FadeOut(x_rays), FadeOut(heat_glow), run_time=0.40)
        self.play(ReplacementTransform(tube_bg, target_bg), highlight_box.animate.scale(4.5).move_to([0.0, 0.15, 0.0]), run_time=1.35)
        self.play(FadeOut(highlight_box), run_time=0.28)
        zoom_note = label("One electron, one tungsten nucleus", 20, WHITE_TEXT, max_width=5.0).move_to([0.0, -1.95, 0.0])
        self.play(FadeIn(zoom_note), run_time=0.45)
        self.wait(0.75)

        micro = self.make_microscopic_view()
        darken = Rectangle(width=14.4, height=8.2, stroke_width=0, fill_color=BG, fill_opacity=0.78).set_z_index(-4)
        self.play(FadeIn(darken), run_time=0.55)
        self.play(FadeOut(target_bg), FadeOut(zoom_note), run_time=0.35)
        self.play(FadeIn(micro["nucleus"]), FadeIn(micro["incoming_label"]), FadeIn(micro["force"]), FadeIn(micro["before_energy"]), FadeIn(micro["electron"]), run_time=0.80)
        self.set_caption("The electron follows a curved scattering trajectory in the nuclear electric field", "The path shown here is numerically integrated from a relativistic momentum equation for classical Coulomb scattering.", CYAN)
        self.play(Create(micro["dashed_in"]), run_time=0.65)
        self.play(MoveAlongPath(micro["electron"], micro["incoming_path"], rate_func=linear), run_time=1.85)
        self.play(FadeOut(micro["force"]), Flash(micro["emit_point"], color=GOLD, flash_radius=0.38, line_length=0.16), run_time=0.55)
        self.play(Create(micro["photon"]), FadeIn(micro["photon_energy"]), run_time=1.05)
        self.play(Create(micro["dashed_out"]), FadeIn(micro["outgoing_label"]), run_time=0.58)
        self.play(MoveAlongPath(micro["electron"], micro["outgoing_path"], rate_func=linear), run_time=2.10)
        self.play(FadeIn(micro["after_energy"]), FadeIn(micro["conservation"]), run_time=0.70)
        self.set_caption("A bremsstrahlung photon carries away part of the electron's kinetic energy", "The electron continues outward on a new unbound scattering path after the emission event.", GOLD)
        self.wait(1.15)

        micro_group = VGroup(darken, micro["nucleus"], micro["incoming_label"], micro["outgoing_label"], micro["dashed_in"], micro["dashed_out"], micro["electron"], micro["photon"], micro["before_energy"], micro["photon_energy"], micro["after_energy"], micro["conservation"])
        tube_bg2 = tube_scene_background().move_to([0.0, 0.08, 0.0])
        callouts2 = tube_callouts()
        self.play(FadeOut(micro_group), FadeIn(tube_bg2), FadeIn(callouts2), run_time=1.10)
        self.set_caption("Inside the target, many electrons undergo different encounters", "Different deflections produce x-rays with different photon energies.", GOLD)
        self.animate_tube_electrons(count=8, runtime=2.0)
        waves2 = VGroup(photon_packet(np.array([2.20, 0.18, 0.0]), np.array([1.35, -2.52, 0.0]), color=X_RAY, cycles=7), photon_packet(np.array([2.20, 0.18, 0.0]), np.array([2.15, -2.70, 0.0]), color=X_RAY_SECOND, cycles=10), photon_packet(np.array([2.20, 0.18, 0.0]), np.array([2.95, -2.62, 0.0]), color=X_RAY, cycles=9), photon_packet(np.array([2.20, 0.18, 0.0]), np.array([3.75, -2.35, 0.0]), color=X_RAY_SECOND, cycles=8))
        heat_glow2 = Circle(radius=0.34, stroke_width=0, fill_color=HEAT, fill_opacity=0.17).move_to([2.20, 0.18, 0.0])
        self.play(FadeIn(heat_glow2), LaggedStart(*[Create(ray) for ray in waves2], lag_ratio=0.14), run_time=2.05)
        self.wait(0.65)

        self.play(FadeOut(callouts2), FadeOut(waves2), FadeOut(heat_glow2), FadeOut(tube_bg2), run_time=0.55)
        self.set_caption("These different energy losses produce a continuous bremsstrahlung spectrum", "The maximum photon energy is limited by the 35 kV accelerating voltage.", GOLD)
        axes = Axes(x_range=[0, 35, 5], y_range=[0, 1.15, 0.25], x_length=10.0, y_length=4.9, tips=False, axis_config={"color": MUTED, "stroke_width": 2.4}, x_axis_config={"include_numbers": False}, y_axis_config={"include_numbers": False}).move_to([0.35, -0.20, 0.0])
        axes.x_axis.add_numbers(x_values=[0, 10, 20, 30, 35], font_size=21, color=MUTED, num_decimal_places=0)
        x_label = label("Photon energy (keV)", 23, WHITE_TEXT, max_width=4.0).move_to([0.35, -3.04, 0.0])
        y_label = label("Relative intensity", 21, WHITE_TEXT, max_width=2.4).rotate(PI / 2).move_to([-5.35, -0.20, 0.0])
        heading = label("Continuous bremsstrahlung", 24, GOLD, max_width=4.8).move_to([0.35, 2.62, 0.0])
        self.play(FadeIn(axes), FadeIn(x_label), FadeIn(y_label), FadeIn(heading), run_time=1.0)
        energies = np.linspace(0.18, VOLTAGE_KV, 320)
        curve_points = [axes.c2p(float(en), float(continuum_model(en))) for en in energies]
        continuum_curve = VMobject(stroke_color=GOLD, stroke_width=4.2)
        continuum_curve.set_points_smoothly(curve_points)
        sample_energies = [5.0, 10.0, 15.0, 22.0, 28.0, 33.0]
        sample_waves = VGroup(*[photon_packet(np.array([-4.85, 1.90, 0.0]), axes.c2p(en, float(continuum_model(en))) + np.array([0.0, 0.18, 0.0]), color=X_RAY if i % 2 == 0 else X_RAY_SECOND, amplitude=0.045, cycles=5, width=2.6) for i, en in enumerate(sample_energies)])
        sample_dots = VGroup(*[Dot(axes.c2p(en, float(continuum_model(en))), radius=0.065, color=CYAN) for en in sample_energies])
        self.play(LaggedStart(*[Create(w) for w in sample_waves], lag_ratio=0.18), run_time=2.4)
        self.play(LaggedStart(*[FadeIn(d) for d in sample_dots], lag_ratio=0.14), run_time=0.9)
        self.play(FadeOut(sample_waves), FadeOut(sample_dots), Create(continuum_curve), run_time=1.8)
        cutoff_line = DashedLine(axes.c2p(35, 0), axes.c2p(35, 1.05), dash_length=0.12, stroke_color=CYAN, stroke_width=2.1)
        cutoff_label = label("35 keV cutoff", 20, CYAN, max_width=2.6).move_to([4.75, 2.10, 0.0])
        equation = math_label(r"E_{\gamma,\max}=eV_0=35\,\mathrm{keV}\qquad\lambda_{\min}=\frac{hc}{eV_0}\approx0.0354\,\mathrm{nm}", 29, GOLD).move_to([0.00, -3.55, 0.0])
        equation.scale_to_fit_width(min(equation.width, 12.0))
        self.play(Create(cutoff_line), FadeIn(cutoff_label), run_time=0.85)
        self.play(FadeOut(self.footer), FadeIn(equation), run_time=0.90)
        self.wait(3.6)


if __name__ == "__main__":
    pass

