from manim import *
from manim_slides import Slide
import numpy as np


# ---------------------------------------------------------------------------
# Color + method definitions
# ---------------------------------------------------------------------------

METHOD_PI0 = {"name": "π₀", "color": "#D4A0C0"}            # light pink
METHOD_VGPS = {"name": "π₀-V-GPS", "color": "#8B5DAA"}     # darker purple
METHOD_REASON = {"name": "π₀-reason", "color": "#A0A0A0"}  # grey
METHOD_SEAL = {"name": "SEAL", "color": "#E88A2A"}          # orange

METHODS = [METHOD_PI0, METHOD_VGPS, METHOD_REASON, METHOD_SEAL]

DATASETS = [
    {"name": "LIBERO-10", "train": "LIBERO-10", "compose": "LIBERO-10 Compose"},
    {"name": "LIBERO-100-Basket", "train": "LIBERO-100-Basket", "compose": "LIBERO-100-Basket Compose"},
    {"name": "LIBERO-100", "train": "LIBERO-100", "compose": "LIBERO-100 Compose"},
]


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def build_method_card(method, width=2.5, height=0.7):
    """A colored card representing one method."""
    rect = RoundedRectangle(
        width=width, height=height, corner_radius=0.15,
        fill_color=method["color"], fill_opacity=0.9,
        stroke_color=WHITE, stroke_width=1.5,
    )
    label = Text(method["name"], font_size=22, color=WHITE)
    label.move_to(rect)
    return VGroup(rect, label)


def build_dataset_row(dataset):
    """A row showing a dataset name with train and compose sub-labels."""
    main = Text(dataset["name"], font_size=20, color=WHITE, weight=BOLD)
    train_label = Text(dataset["train"], font_size=14, color=GREEN_B)
    compose_label = Text(dataset["compose"], font_size=14, color=YELLOW)
    sub = VGroup(train_label, compose_label).arrange(RIGHT, buff=0.4)
    col = VGroup(main, sub).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
    return col


def build_bar(value, color, bar_width, max_height, bottom_y, x):
    """Build a single bar with a value label on top."""
    bar_h = value / 100.0 * max_height
    bar = Rectangle(
        width=bar_width, height=bar_h,
        fill_color=color, fill_opacity=0.85,
        stroke_color=WHITE, stroke_width=1,
    )
    bar.move_to([x, bottom_y + bar_h / 2, 0])
    val = Text(str(value), font_size=16, color=WHITE)
    val.next_to(bar, UP, buff=0.08)
    return bar, val


def build_y_axis(anchor_x, bottom_y, max_height, tick_values):
    """Build a y-axis line with labeled tick marks. Returns VGroup."""
    axis = Line(
        [anchor_x, bottom_y, 0],
        [anchor_x, bottom_y + max_height + 0.5, 0],
        color=GREY_B, stroke_width=2,
    )
    label = Text("Success Rate (%)", font_size=16, color=GREY_B)
    label.rotate(PI / 2).next_to(axis, LEFT, buff=0.15)

    ticks = VGroup()
    for val in tick_values:
        y = bottom_y + (val / 100.0) * max_height
        tick = Line(
            [anchor_x - 0.15, y, 0], [anchor_x + 0.15, y, 0],
            color=GREY_B, stroke_width=1,
        )
        tick_label = Text(str(val), font_size=12, color=GREY_B)
        tick_label.next_to(tick, LEFT, buff=0.08)
        ticks.add(VGroup(tick, tick_label))

    return VGroup(axis, label, ticks)


def animate_bar_grow(scene, bar, val_text, method_label, x, bottom_y):
    """Animate a bar growing from zero height, with its value and label."""
    bar_target = bar.copy()
    bar.stretch_to_fit_height(0.01)
    bar.move_to([x, bottom_y + 0.005, 0])
    scene.play(
        bar.animate.become(bar_target),
        FadeIn(val_text),
        FadeIn(method_label),
        run_time=0.6,
    )


def build_bar_group(values, methods, bar_width, max_height, bottom_y, center_x, gap):
    """Build bars for one cluster (e.g. ID or Compose). Returns list of (bar, val, label, x)."""
    n = len(values)
    start_x = center_x - (n - 1) * gap / 2
    items = []
    for i, (val, method) in enumerate(zip(values, methods)):
        x = start_x + i * gap
        bar, val_text = build_bar(val, method["color"], bar_width, max_height, bottom_y, x)
        method_label = Text(method["name"], font_size=12, color=method["color"])
        method_label.next_to(bar, DOWN, buff=0.06)
        items.append((bar, val_text, method_label, x))
    return items


def animate_paired_chart(
    scene, training_label, id_label, compose_label,
    id_values, compose_values, methods,
    bar_width=0.55, max_height=3.5, bottom_y=-2.0,
    cluster_gap=3.2, bar_gap=0.7,
    persist=None,
):
    """Animate a paired ID + Compose bar chart for one training dataset."""
    # Title
    title = Text(f"{training_label} Training Dataset", font_size=26, color=WHITE, slant=ITALIC)
    title.to_edge(DOWN, buff=0.15)

    # Two cluster centers
    left_cx = -cluster_gap / 2
    right_cx = cluster_gap / 2

    # Cluster labels
    id_text = Text(id_label, font_size=18, color=WHITE)
    id_text.move_to([left_cx, bottom_y - 0.6, 0])
    compose_header = Text("Behavior\nComposition", font_size=16, color=WHITE)
    compose_text = Text(compose_label, font_size=14, color=GREY_B)
    compose_group = VGroup(compose_header, compose_text).arrange(DOWN, buff=0.1)
    compose_group.move_to([right_cx, bottom_y - 0.7, 0])

    # Y-axis
    leftmost_x = left_cx - (len(methods) - 1) * bar_gap / 2 - bar_width / 2 - 0.3
    y_axis_group = build_y_axis(leftmost_x, bottom_y, max_height, [0, 20, 40, 60, 80, 100])

    # Build bars
    id_bars = build_bar_group(id_values, methods, bar_width, max_height, bottom_y, left_cx, bar_gap)
    compose_bars = build_bar_group(compose_values, methods, bar_width, max_height, bottom_y, right_cx, bar_gap)

    # Animate
    scene.next_slide(f"chart-{training_label}-axes")
    scene.play(Write(title), FadeIn(y_axis_group), FadeIn(id_text), FadeIn(compose_group), run_time=0.6)
    scene.wait(0.3)

    # ID bars
    for bar, val_text, method_label, x in id_bars:
        scene.next_slide(f"chart-{training_label}-id-{method_label.text}")
        animate_bar_grow(scene, bar, val_text, method_label, x, bottom_y)
        scene.wait(0.3)

    # Compose bars
    for bar, val_text, method_label, x in compose_bars:
        scene.next_slide(f"chart-{training_label}-compose-{method_label.text}")
        animate_bar_grow(scene, bar, val_text, method_label, x, bottom_y)
        scene.wait(0.3)

    scene.next_slide(f"chart-{training_label}-hold")
    scene.wait(1.5)

    scene.next_slide(f"chart-{training_label}-clear")
    persist_set = set(persist) if persist else set()
    scene.play(*[FadeOut(m) for m in scene.mobjects if m not in persist_set], run_time=0.6)
    scene.wait(0.3)


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------

class Figure2A(Slide):
    def construct(self):
        # ===== PART 1: Introduce methods as a cast of characters =====
        title = Text("Methods", font_size=36, color=WHITE).to_edge(UP, buff=0.5)

        self.next_slide("title-methods")
        self.play(Write(title), run_time=0.6)
        self.wait(0.3)

        cards = VGroup(*[build_method_card(m) for m in METHODS])
        cards.arrange(RIGHT, buff=0.5)
        cards.move_to(ORIGIN)

        for i, card in enumerate(cards):
            self.next_slide(f"introduce-{METHODS[i]['name']}")
            self.play(FadeIn(card, shift=UP * 0.3), run_time=0.5)
            self.wait(0.3)

        self.next_slide("methods-settle")
        self.wait(0.5)

        # Shrink methods into a horizontal roster at the top
        small_cards = VGroup(*[build_method_card(m, width=1.6, height=0.45) for m in METHODS])
        small_cards.arrange(RIGHT, buff=0.3)
        small_cards.to_edge(UP, buff=0.4).shift(RIGHT * 1.5)

        self.next_slide("methods-to-roster")
        self.play(
            FadeOut(title),
            *[ReplacementTransform(cards[i], small_cards[i]) for i in range(4)],
            run_time=0.8,
        )
        self.wait(0.3)

        # ===== PART 2: Introduce datasets as vertical roster =====
        ds_title = Text("Datasets", font_size=28, color=WHITE)
        ds_title.move_to([0, 2.0, 0])

        self.next_slide("title-datasets")
        self.play(Write(ds_title), run_time=0.5)
        self.wait(0.3)

        ds_rows = VGroup(*[build_dataset_row(d) for d in DATASETS])
        ds_rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        ds_rows.move_to(ORIGIN)

        # Introduce first dataset (LIBERO-10)
        self.next_slide(f"introduce-{DATASETS[0]['name']}")
        self.play(FadeIn(ds_rows[0], shift=RIGHT * 0.3), run_time=0.5)
        self.wait(0.3)

        # ---- ID vs Compose explanation (right after LIBERO-10) ----
        # LHS: LIBERO-10 = 1 block
        id_block = RoundedRectangle(
            width=2.0, height=0.7, corner_radius=0.12,
            fill_color=GREEN_E, fill_opacity=0.5,
            stroke_color=GREEN_B, stroke_width=2,
        )
        lhs_title = Text("LIBERO-10", font_size=18, color=GREEN_B, weight=BOLD)
        lhs_caption = Text("1 task = 1 skill", font_size=13, color=GREY_B)
        lhs_group = VGroup(lhs_title, id_block, lhs_caption).arrange(DOWN, buff=0.25)
        lhs_group.move_to(RIGHT * 3 + DOWN * 0.5)

        # RHS: LIBERO-10 Compose = 3 stacked blocks
        compose_blocks = VGroup()
        block_colors = [GREEN_C, YELLOW_C, ORANGE]
        for color in block_colors:
            block = RoundedRectangle(
                width=2.0, height=0.7, corner_radius=0.12,
                fill_color=color, fill_opacity=0.3,
                stroke_color=color, stroke_width=2,
            )
            compose_blocks.add(block)
        compose_blocks.arrange(UP, buff=0.08)

        rhs_title = Text("LIBERO-10 Compose", font_size=18, color=YELLOW_C, weight=BOLD)
        rhs_caption = Text("1 task = multiple skills", font_size=13, color=GREY_B)
        rhs_group = VGroup(rhs_title, compose_blocks, rhs_caption).arrange(DOWN, buff=0.25)
        rhs_group.move_to(RIGHT * 3 + DOWN * 0.5)

        vs_text = Text("vs", font_size=22, color=WHITE)

        # Position all three side by side upfront
        lhs_group.move_to(LEFT * 3 + DOWN * 0.5)
        rhs_group.move_to(RIGHT * 3 + DOWN * 0.5)
        vs_text.move_to(DOWN * 0.5)

        self.next_slide("id-vs-compose-lhs")
        self.play(FadeIn(lhs_group, shift=RIGHT * 0.2), run_time=0.5)
        self.wait(0.3)

        self.next_slide("id-vs-compose-vs")
        self.play(FadeIn(vs_text), run_time=0.3)
        self.wait(0.3)

        self.next_slide("id-vs-compose-rhs")
        self.play(FadeIn(rhs_group, shift=LEFT * 0.2), run_time=0.5)
        self.wait(0.3)

        self.next_slide("id-vs-compose-hold")
        self.wait(1.0)

        explanation = VGroup(lhs_group, vs_text, rhs_group)

        self.next_slide("id-vs-compose-shrink")
        self.play(
            explanation.animate.scale(0.35).to_corner(DR, buff=0.2),
            run_time=0.6,
        )
        self.wait(0.3)

        # Introduce remaining datasets
        for i in range(1, len(DATASETS)):
            self.next_slide(f"introduce-{DATASETS[i]['name']}")
            self.play(FadeIn(ds_rows[i], shift=RIGHT * 0.3), run_time=0.5)
            self.wait(0.3)

        self.next_slide("datasets-settle")
        self.wait(0.5)

        # Shrink datasets into a vertical roster on the left
        small_ds = VGroup(*[Text(d["name"], font_size=16, color=WHITE) for d in DATASETS])
        small_ds.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        small_ds.to_edge(LEFT, buff=0.4).shift(DOWN * 0.5)

        self.next_slide("datasets-to-roster")
        self.play(
            FadeOut(ds_title),
            *[ReplacementTransform(ds_rows[i], small_ds[i]) for i in range(3)],
            run_time=0.8,
        )
        self.wait(0.3)

        # ===== PART 3: Train / Eval explanation =====
        train_text = Text("Train on:", font_size=22, color=GREEN_B).move_to([0, 1.5, 0])
        train_sets = VGroup(
            *[Text(d["train"], font_size=18, color=GREEN_B) for d in DATASETS]
        ).arrange(RIGHT, buff=0.6).next_to(train_text, DOWN, buff=0.3)

        self.next_slide("train-on")
        self.play(Write(train_text), run_time=0.4)
        self.wait(0.3)
        self.play(
            LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in train_sets], lag_ratio=0.15),
            run_time=0.6,
        )
        self.wait(0.3)

        eval_text = Text("Evaluate on:", font_size=22, color=YELLOW).next_to(train_sets, DOWN, buff=0.5)
        eval_id = Text("ID (in-distribution test sets)", font_size=18, color=YELLOW)
        eval_compose = Text("Compose (compositional generalization)", font_size=18, color=YELLOW)
        eval_group = VGroup(eval_id, eval_compose).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        eval_group.next_to(eval_text, DOWN, buff=0.3)

        self.next_slide("eval-on")
        self.play(Write(eval_text), run_time=0.4)
        self.wait(0.3)
        self.play(FadeIn(eval_id, shift=UP * 0.2), run_time=0.4)
        self.wait(0.3)

        self.next_slide("eval-compose")
        self.play(FadeIn(eval_compose, shift=UP * 0.2), run_time=0.4)
        self.wait(0.3)

        self.next_slide("clear-explanation")
        self.wait(0.5)
        self.play(
            FadeOut(train_text), FadeOut(train_sets),
            FadeOut(eval_text), FadeOut(eval_group),
            run_time=0.5,
        )
        self.wait(0.3)

        # ===== PART 4: LIBERO-10 paired chart =====
        self.next_slide("clear-rosters")
        self.play(FadeOut(small_cards), FadeOut(small_ds), run_time=0.4)
        self.wait(0.3)

        animate_paired_chart(
            self,
            training_label="LIBERO-10",
            id_label="ID (LIBERO-10)",
            compose_label="LIBERO-10-Compose",
            id_values=[85, 90, 92, 96],
            compose_values=[14, 16, 18, 17],
            methods=METHODS,
            persist=[explanation],
        )

        # ===== PART 5: LIBERO-100-Basket paired chart =====
        animate_paired_chart(
            self,
            training_label="LIBERO-100-Basket",
            id_label="ID (LIBERO-10)",
            compose_label="LIBERO-100-Basket\n-Compose",
            id_values=[85, 89, 86, 94],
            compose_values=[11, 13, 23, 26],
            methods=METHODS,
            persist=[explanation],
        )

        # ===== PART 6: LIBERO-100 paired chart =====
        animate_paired_chart(
            self,
            training_label="LIBERO-100",
            id_label="ID (LIBERO-10)",
            compose_label="LIBERO-100-Compose",
            id_values=[85, 87, 89, 97],
            compose_values=[16, 16, 38, 53],
            methods=METHODS,
            persist=[explanation],
        )
