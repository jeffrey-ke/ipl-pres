from manim import *
from manim_slides import Slide
import numpy as np
from annotation_pipeline import build_llm_icon


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def build_obs_action_tuple(index, font_size=20):
    """A single (oᵢ, aᵢ) tuple as MathTex."""
    tex = MathTex(f"(o_{index},\\, a_{index})", font_size=font_size, color=GREY_B)
    return tex


def build_set_notation(num_tuples=6, font_size=20):
    """Build { (o₁,a₁), (o₂,a₂), ..., (oₜ,aₜ) } as a VGroup.

    Returns (full_group, tuple_mobjects) where tuple_mobjects is a list
    of the individual tuple MathTex objects for later animation.
    """
    elements = []
    tuples = []
    lbrace = MathTex(r"\{", font_size=font_size + 4, color=WHITE)
    elements.append(lbrace)

    for i in range(1, num_tuples + 1):
        t = build_obs_action_tuple(i, font_size=font_size)
        tuples.append(t)
        elements.append(t)
        if i < num_tuples:
            comma = MathTex(",", font_size=font_size, color=WHITE)
            elements.append(comma)

    rbrace = MathTex(r"\}", font_size=font_size + 4, color=WHITE)
    elements.append(rbrace)

    group = VGroup(*elements).arrange(RIGHT, buff=0.15)
    return group, tuples


def build_subtask_room(label_text, tuple_indices, color, width=3.2, height=2.5):
    """A rounded rectangle 'room' for a sub-task.

    Returns dict with 'box', 'label', 'tuple_texts', 'group'.
    """
    box = RoundedRectangle(
        width=width, height=height, corner_radius=0.15,
        fill_color=color, fill_opacity=0.12,
        stroke_color=color, stroke_width=2,
    )
    label = Text(label_text, font_size=16, color=color, weight=BOLD)
    label.next_to(box, UP, buff=0.1)

    # Small tuple labels inside the room
    tuple_texts = VGroup()
    for idx in tuple_indices:
        t = MathTex(f"(o_{idx},\\, a_{idx})", font_size=24, color=GREY_B)
        tuple_texts.add(t)
    tuple_texts.arrange(RIGHT, buff=0.15)
    tuple_texts.move_to(box.get_center() + DOWN * 0.3)

    group = VGroup(box, label, tuple_texts)
    return {"box": box, "label": label, "tuple_texts": tuple_texts, "group": group}


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------

class DataGeneration(Slide):
    def construct(self):

        # ===== Phase 1: Show LIBERO data =====

        # Task prompt
        task_text = Text(
            '"pick up the bowl on the shelf"',
            font_size=28, color=WHITE,
        )
        task_label = Text("Task instruction  ℓᵗ", font_size=16, color=BLUE_B)

        # Observation-action set
        set_group, tuples = build_set_notation(num_tuples=6, font_size=18)

        # Arrange inside container area
        inner = VGroup(task_text, set_group).arrange(DOWN, buff=0.6)

        # Container box
        container_box = SurroundingRectangle(
            inner, buff=0.4, corner_radius=0.2,
            color=BLUE_B, stroke_width=2,
            fill_color=BLUE_E, fill_opacity=0.15,
        )
        task_label.next_to(container_box, UP, buff=0.12)
        container = VGroup(container_box, task_label, task_text, set_group)
        container.move_to(UP * 0.5)

        # Caption
        caption = Text("This is what LIBERO provides", font_size=20, color=GREY_A)
        caption.next_to(container_box, DOWN, buff=0.35)

        # Animate Phase 1
        self.next_slide("task-prompt")
        self.play(FadeIn(task_text, shift=DOWN * 0.2), run_time=0.6)
        self.wait(0.3)

        self.next_slide("task-label")
        self.play(FadeIn(task_label), run_time=0.4)
        self.wait(0.3)

        self.next_slide("container-box")
        self.play(Create(container_box), run_time=0.6)
        self.wait(0.3)

        self.next_slide("obs-action-set")
        self.play(
            LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in set_group], lag_ratio=0.06),
            run_time=0.8,
        )
        self.wait(0.3)

        self.next_slide("libero-caption")
        self.play(FadeIn(caption, shift=UP * 0.15), run_time=0.5)
        self.wait(0.3)

        # ===== Phase 2: VLM arrives =====

        vlm = build_llm_icon("Gemini-2.5-Pro", fill_color=BLUE_D, width=2.4, height=0.65)
        vlm.move_to(UP * 3.8)

        self.next_slide("vlm-arrives")
        self.play(
            vlm.animate.move_to(container_box.get_top() + UP * 0.8),
            run_time=0.7,
        )
        self.wait(0.3)

        # VLM "processes" — flash effect on container
        self.next_slide("vlm-scans")
        flash_rect = container_box.copy().set_fill(YELLOW, opacity=0.25).set_stroke(YELLOW, width=3)
        self.play(FadeIn(flash_rect, run_time=0.3))
        self.play(FadeOut(flash_rect, run_time=0.4))
        self.wait(0.3)

        # ===== Phase 3: Divide into sub-task rooms =====

        # Fade out caption and the original container elements
        self.next_slide("clear-for-division")
        self.play(
            FadeOut(caption),
            FadeOut(container_box),
            FadeOut(task_label),
            run_time=0.5,
        )
        self.wait(0.3)

        # Keep task text, move it up; keep tuples for redistribution
        self.next_slide("task-text-up")
        self.play(task_text.animate.to_edge(UP, buff=0.4), run_time=0.5)
        self.wait(0.3)

        # Define sub-tasks
        subtask_defs = [
            {"label": "reach for bowl", "indices": [1, 2], "color": GREEN_C},
            {"label": "grasp bowl", "indices": [3, 4], "color": YELLOW_C},
            {"label": "lift bowl from shelf", "indices": [5, 6], "color": ORANGE},
        ]

        rooms = []
        for sd in subtask_defs:
            room = build_subtask_room(
                sd["label"], sd["indices"], sd["color"],
                width=3.0, height=2.2,
            )
            rooms.append(room)

        room_groups = VGroup(*[r["group"] for r in rooms])
        room_groups.arrange(RIGHT, buff=0.4)
        room_groups.move_to(DOWN * 0.8)

        # Animate rooms appearing one at a time
        for i, (room, sd) in enumerate(zip(rooms, subtask_defs)):
            self.next_slide(f"divide-room-{i+1}")
            self.play(
                FadeIn(room["box"], shift=UP * 0.2),
                FadeIn(room["label"], shift=DOWN * 0.1),
                run_time=0.5,
            )
            self.wait(0.3)

        # Animate tuples sliding into their rooms
        # tuples[0..5] → rooms[0] gets [0,1], rooms[1] gets [2,3], rooms[2] gets [4,5]
        assignments = [(0, 1), (2, 3), (4, 5)]

        self.next_slide("partition-tuples")
        anims = []
        for room_idx, (start, end) in enumerate(assignments):
            target_center = rooms[room_idx]["tuple_texts"].get_center()
            for j, t_idx in enumerate(range(start, end + 1)):
                target_pos = rooms[room_idx]["tuple_texts"][j].get_center()
                anims.append(tuples[t_idx].animate.move_to(target_pos).scale(0.85))

        self.play(*anims, run_time=1.0)
        self.wait(0.3)

        # Fade out the original tuples, show the room's own tuple texts
        self.next_slide("show-room-tuples")
        # Remove set notation elements that aren't tuples (braces, commas)
        non_tuple_elements = [m for m in set_group if m not in tuples]
        self.play(
            *[FadeOut(m) for m in non_tuple_elements],
            *[FadeOut(t) for t in tuples],
            *[FadeIn(r["tuple_texts"]) for r in rooms],
            run_time=0.6,
        )
        self.wait(0.3)

        # ===== Phase 4: VLM exits, final caption =====

        self.next_slide("vlm-exits")
        self.play(
            vlm.animate.shift(UP * 3).set_opacity(0),
            run_time=0.5,
        )
        self.remove(vlm)
        self.wait(0.3)

        self.next_slide("new-dataset-caption")
        new_caption = Text("Reasoning-annotated dataset", font_size=22, color=YELLOW)
        new_caption.next_to(room_groups, DOWN, buff=0.4)
        self.play(FadeIn(new_caption, shift=UP * 0.15), run_time=0.5)
        self.wait(0.3)

        # Hold and fade
        self.next_slide("final-hold")
        self.wait(1.5)

        self.next_slide("fade-out")
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
