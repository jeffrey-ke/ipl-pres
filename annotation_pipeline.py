from manim import *
import numpy as np
from transformer_tokens import build_container


# ---------------------------------------------------------------------------
# Composable primitives
# ---------------------------------------------------------------------------

def build_timeline(x_start=-5.5, x_end=5.5, y=0.0, color=WHITE, stroke_width=3):
    """Create a horizontal timeline with endpoint dots."""
    line = Line(
        start=[x_start, y, 0], end=[x_end, y, 0],
        color=color, stroke_width=stroke_width,
    )
    dot_l = Dot([x_start, y, 0], radius=0.08, color=color)
    dot_r = Dot([x_end, y, 0], radius=0.08, color=color)
    return line, dot_l, dot_r


def build_llm_icon(label_text="Gemini", fill_color=BLUE_D, width=2.0, height=0.7):
    """Rounded rectangle representing an LLM."""
    rect = RoundedRectangle(
        width=width, height=height, corner_radius=0.2,
        fill_color=fill_color, fill_opacity=0.9,
        stroke_color=BLUE_A, stroke_width=2,
    )
    label = Text(label_text, font_size=20, color=WHITE)
    label.move_to(rect)
    return VGroup(rect, label)


def build_subdivision_marker(
    x, timeline_y, caption_text,
    tick_height=0.35, marker_color=GREEN_C, caption_color=GREEN_B,
    caption_font_size=15,
):
    """Create a dot + downward tick + caption at position x on the timeline."""
    dot = Dot([x, timeline_y, 0], radius=0.07, color=marker_color)
    tick = DashedLine(
        start=[x, timeline_y, 0],
        end=[x, timeline_y - tick_height, 0],
        dash_length=0.06, color=marker_color, stroke_width=2,
    )
    caption = Text(caption_text, font_size=caption_font_size, color=caption_color)
    caption.next_to(tick, DOWN, buff=0.1)
    group = VGroup(dot, tick, caption)
    return {"dot": dot, "tick": tick, "caption": caption, "group": group}


def animate_llm_scan(scene, llm_group, connector, subdivisions, slide_time=0.4, drop_time=0.3):
    """Slide LLM along timeline, dropping markers at each subdivision."""
    for i, sub in enumerate(subdivisions):
        caption_text = sub["caption"].text.replace("\n", " ")
        target_x = sub["dot"].get_center()[0]
        rt = slide_time * 1.5 if i == 0 else slide_time
        scene.next_section(f"llm-slide-to-{i+1}")
        scene.play(llm_group.animate.set_x(target_x), run_time=rt)
        scene.next_section(f"drop-marker-{i+1}-{caption_text}")
        scene.play(
            FadeIn(sub["dot"], scale=2),
            Create(sub["tick"]),
            FadeIn(sub["caption"], shift=UP * 0.15),
            run_time=drop_time,
        )


def animate_compression(scene, compress, run_time=1.2):
    """Fade captions, converge markers, replace with '...' text."""
    if not compress:
        return None
    mid_x = np.mean([s["dot"].get_center()[0] for s in compress])
    mid_y = compress[0]["caption"].get_center()[1]

    scene.next_section("compress-fade-captions")
    scene.play(
        *[FadeOut(s["caption"]) for s in compress],
        run_time=run_time * 0.3,
    )
    scene.next_section("compress-converge-markers")
    scene.play(
        *[s["dot"].animate.move_to([mid_x, s["dot"].get_center()[1], 0]).set_opacity(0) for s in compress],
        *[s["tick"].animate.move_to([mid_x, s["tick"].get_center()[1], 0]).set_opacity(0) for s in compress],
        run_time=run_time * 0.4,
    )
    scene.next_section("compress-show-ellipsis")
    ellipsis = Text("...", font_size=36, color=GREY_A)
    ellipsis.move_to([mid_x, mid_y, 0])
    scene.play(FadeIn(ellipsis, scale=1.5), run_time=run_time * 0.3)
    return ellipsis


def build_reasoning_block(plans, completed, current, font_size=16):
    """Build the structured reasoning format as a VGroup of text lines."""
    plans_str = ", ".join(plans)
    done_str = ", ".join(completed) if completed else "(none)"
    lines = VGroup(
        Text(f"Plans: {plans_str}, ...", font_size=font_size, color=WHITE),
        Text(f"What has been done: {done_str}", font_size=font_size, color=GREY_B),
        Text(f"Now I need to do: {current}", font_size=font_size, color=YELLOW),
    )
    lines.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    return lines


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------

class AnnotationPipeline(Scene):
    def construct(self):
        timeline_y = 0.0
        tl_left, tl_right = -5.5, 5.5

        # --- Phase 1: Task instruction ---
        task_text = Text(
            '"pick up the top slice of cheese in this bin"',
            font_size=30, color=WHITE,
        ).move_to([0, 3.2, 0])
        task_box = SurroundingRectangle(task_text, buff=0.2, color=BLUE_B, corner_radius=0.15)
        task_label = Text("Task instruction  \u2113\u1d4d", font_size=18, color=BLUE_B)
        task_label.next_to(task_box, UP, buff=0.1)

        self.next_section("task-text")
        self.play(Write(task_text), run_time=1.0)

        self.next_section("task-box")
        self.play(FadeIn(task_box), FadeIn(task_label), run_time=0.5)

        # --- Phase 2: Timeline ---
        tl_line, tl_dot_l, tl_dot_r = build_timeline(tl_left, tl_right, timeline_y)
        t0_label = Text("t=0", font_size=16, color=GREY_B).next_to(tl_dot_l, DOWN, buff=0.15)
        tT_label = Text("t=T", font_size=16, color=GREY_B).next_to(tl_dot_r, DOWN, buff=0.15)
        brace = Brace(tl_line, DOWN, color=GREY_A)
        brace_label = Text("Full demonstration episode", font_size=18, color=GREY_A)
        brace_label.next_to(brace, DOWN, buff=0.1)

        self.next_section("timeline")
        self.play(
            Create(tl_line), FadeIn(tl_dot_l), FadeIn(tl_dot_r),
            FadeIn(t0_label), FadeIn(tT_label),
            run_time=0.8,
        )

        self.next_section("timeline-brace")
        self.play(FadeIn(brace), FadeIn(brace_label), run_time=0.5)

        # --- Phase 3: LLM arrives ---
        llm = build_llm_icon("Gemini-2.5-Pro")
        llm.move_to([tl_left, 5, 0])
        connector = always_redraw(lambda: DashedLine(
            llm.get_bottom(),
            [llm.get_x(), timeline_y + 0.1, 0],
            dash_length=0.1, color=BLUE_A, stroke_width=2,
        ))
        self.add(connector)

        self.next_section("llm-arrives")
        self.play(
            llm.animate.move_to([tl_left, 1.5, 0]),
            FadeOut(brace), FadeOut(brace_label),
            run_time=0.8,
        )

        # --- Phase 4: LLM scans and drops markers ---
        captions = [
            "reach for\ncheese", "grasp\ncheese", "lift\ncheese",
            "move over\nbin", "align with\nbin", "release\ncheese",
        ]
        fractions = [0.08, 0.23, 0.40, 0.58, 0.75, 0.92]
        subdivisions = []
        for frac, cap in zip(fractions, captions):
            x = tl_left + frac * (tl_right - tl_left)
            subdivisions.append(build_subdivision_marker(x, timeline_y, cap))

        animate_llm_scan(self, llm, connector, subdivisions)

        # --- Phase 5: LLM exits ---
        self.next_section("llm-exits")
        self.play(
            llm.animate.shift(UP * 4).set_opacity(0),
            run_time=0.6,
        )
        self.remove(llm, connector)

        # --- Phase 6: Compression ---
        keep = subdivisions[:3]
        compress = subdivisions[3:]
        ellipsis = animate_compression(self, compress)

        # --- Phase 7: Reasoning format box ---
        highlight = SurroundingRectangle(
            keep[1]["caption"], buff=0.1, color=YELLOW, corner_radius=0.08,
        )

        self.next_section("highlight-grasp")
        self.play(Create(highlight), run_time=0.4)

        reasoning = build_reasoning_block(
            plans=["reach for cheese", "grasp cheese", "lift cheese"],
            completed=["reach for cheese"],
            current="grasp cheese",
        )
        reasoning_container = build_container(
            reasoning, "Intermediate Reasoning  \u2113\u02b3",
            padding=0.3, color=YELLOW,
        )
        reasoning_container.move_to([0, -2.8, 0])

        arrow = CurvedArrow(
            keep[1]["tick"].get_bottom(),
            reasoning_container.get_top() + UP * 0.1,
            color=YELLOW, stroke_width=2, angle=-TAU / 6,
        )

        self.next_section("reasoning-box")
        self.play(
            FadeIn(reasoning_container, shift=UP * 0.3),
            Create(arrow),
            run_time=1.0,
        )

        # --- Phase 8: Hold and fade ---
        self.next_section("fade-out")
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.0)
