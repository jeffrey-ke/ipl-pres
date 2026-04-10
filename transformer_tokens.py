from manim import *
import numpy as np


def build_layer_stack(
    num_layers=5,
    labels=None,
    layer_width=5.0,
    layer_height=0.6,
    layer_spacing=1.2,
    color_range=(BLUE_E, BLUE_A),
):
    """Build a VGroup of transformer layers, each a (rect, label) pair."""
    if labels is None:
        labels = [f"Layer {i + 1}" for i in range(num_layers)]
    layers = VGroup()
    for i in range(num_layers):
        rect = RoundedRectangle(
            width=layer_width,
            height=layer_height,
            corner_radius=0.15,
            fill_color=interpolate_color(color_range[0], color_range[1], i / max(num_layers - 1, 1)),
            fill_opacity=0.85,
            stroke_color=WHITE,
            stroke_width=1.5,
        )
        label = Text(labels[i], font_size=20, color=WHITE)
        label.move_to(rect)
        layers.add(VGroup(rect, label))
    layers.arrange(UP, buff=layer_spacing - layer_height)
    return layers


def build_container(inner_group, label_text, padding=0.4, color=YELLOW):
    """Wrap a mobject group in a labeled rounded rectangle."""
    box = SurroundingRectangle(
        inner_group, buff=padding, corner_radius=0.2,
        color=color, stroke_width=2,
    )
    label = Text(label_text, font_size=28, color=color)
    label.next_to(box, UP, buff=0.15)
    return VGroup(box, label)


def make_tokens(layer_rect, num_tokens=6, token_size=0.35, colors=None):
    """Create a row of token squares along the top of a layer rect."""
    if colors is None:
        colors = ["#00FF41", "#39FF14", "#7CFC00", "#ADFF2F", "#32CD32", "#00FA9A"]
    tokens = VGroup()
    xs = np.linspace(
        layer_rect.get_left()[0] + 0.5,
        layer_rect.get_right()[0] - 0.5,
        num_tokens,
    )
    for ti, x in enumerate(xs):
        t = RoundedRectangle(
            width=token_size, height=token_size, corner_radius=0.06,
            fill_color=colors[ti % len(colors)], fill_opacity=1,
            stroke_color=WHITE, stroke_width=1,
        )
        t.move_to([x, layer_rect.get_top()[1], 0])
        t.scale(0.01)
        tokens.add(t)
    return tokens


def animate_token_pop(scene, tokens):
    """Scale tokens from near-zero to full size."""
    scene.play(
        LaggedStart(*[t.animate.scale(1 / 0.01) for t in tokens], lag_ratio=0.08),
        run_time=0.6,
    )


def animate_token_travel(scene, tokens, target_y):
    """Move tokens vertically to target_y while fading out, then remove."""
    scene.play(
        LaggedStart(
            *[t.animate.move_to([t.get_center()[0], target_y, 0]).set_opacity(0) for t in tokens],
            lag_ratio=0.05,
        ),
        run_time=0.5,
    )
    scene.remove(*tokens)


def animate_token_exit(scene, tokens):
    """Float tokens upward and fade out, then remove."""
    scene.play(
        LaggedStart(*[t.animate.shift(UP * 1.0).set_opacity(0) for t in tokens], lag_ratio=0.05),
        run_time=0.8,
    )
    scene.remove(*tokens)


# ---------------------------------------------------------------------------
# Example scene: standalone transformer with token flow
# ---------------------------------------------------------------------------

class TransformerTokens(Scene):
    def construct(self):
        layers = build_layer_stack()
        layers.move_to(ORIGIN)

        self.play(
            LaggedStart(*[FadeIn(l, shift=UP * 0.3) for l in layers], lag_ratio=0.15),
            run_time=1.5,
        )
        self.wait(0.3)

        for li, layer in enumerate(layers):
            tokens = make_tokens(layer[0])
            animate_token_pop(self, tokens)
            if li < len(layers) - 1:
                animate_token_travel(self, tokens, layers[li + 1][0].get_bottom()[1])
            else:
                animate_token_exit(self, tokens)

        self.wait(0.5)


# ---------------------------------------------------------------------------
# Example scene: layers wrapped in a VLA container with custom labels
# ---------------------------------------------------------------------------

class VLATransformerTokens(Scene):
    def construct(self):
        layers = build_layer_stack(
            num_layers=4,
            labels=["Self-Attention", "Cross-Attention", "FFN", "Norm"],
            layer_width=4.5,
        )
        container = build_container(layers, "VLA", padding=0.5, color=YELLOW)
        full = VGroup(layers, container).move_to(ORIGIN)

        self.play(FadeIn(container), run_time=0.6)
        self.play(
            LaggedStart(*[FadeIn(l, shift=UP * 0.3) for l in layers], lag_ratio=0.15),
            run_time=1.2,
        )
        self.wait(0.3)

        for li, layer in enumerate(layers):
            tokens = make_tokens(layer[0], num_tokens=5)
            animate_token_pop(self, tokens)
            if li < len(layers) - 1:
                animate_token_travel(self, tokens, layers[li + 1][0].get_bottom()[1])
            else:
                animate_token_exit(self, tokens)

        self.wait(0.5)
