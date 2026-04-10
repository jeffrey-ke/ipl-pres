from manim import *
from manim_slides import Slide
import numpy as np


PI0_COLOR = "#A0A0A0"  # grey, consistent with figure2a


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def build_pi0_icon(width=2.2, height=0.6):
    """Grey rounded rectangle representing the π₀ model."""
    rect = RoundedRectangle(
        width=width, height=height, corner_radius=0.15,
        fill_color=PI0_COLOR, fill_opacity=0.9,
        stroke_color=WHITE, stroke_width=1.5,
    )
    label = Text("π₀", font_size=22, color=WHITE)
    label.move_to(rect)
    return VGroup(rect, label)


def build_training_room(subtask_label, obs_indices, action_indices, color, width=3.6, height=3.0):
    """A sub-task room showing (ℓ, {observations}, {actions}).

    Returns dict with 'box', 'label', 'lang_text', 'obs_text', 'act_text', 'group'.
    """
    box = RoundedRectangle(
        width=width, height=height, corner_radius=0.15,
        fill_color=color, fill_opacity=0.1,
        stroke_color=color, stroke_width=2,
    )

    # Sub-task label at top of box
    label = Text(subtask_label, font_size=14, color=color, weight=BOLD)
    label.next_to(box, UP, buff=0.08)

    # Language description
    lang_row = Text(f'"{subtask_label}"', font_size=16, color=WHITE)

    # Observations
    obs_strs = ", ".join([f"o_{i}" for i in obs_indices])
    obs_text = MathTex(r"\{" + obs_strs + r"\}", font_size=26, color=BLUE_B)

    # Actions
    act_strs = ", ".join([f"a_{i}" for i in action_indices])
    act_text = MathTex(r"\{" + act_strs + r"\}", font_size=26, color=GREEN_B)

    # Arrange vertically inside box
    contents = VGroup(lang_row, obs_text, act_text).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
    contents.move_to(box)

    group = VGroup(box, label, lang_row, obs_text, act_text)
    return {
        "box": box, "label": label,
        "lang_row": lang_row,
        "obs_text": obs_text, "act_text": act_text,
        "group": group,
    }


def build_prediction_pair(gt_label, pred_label, gt_color, pred_color, comparison_symbol="≈"):
    """Build a ground-truth vs prediction comparison row.

    Returns dict with 'gt', 'pred', 'symbol', 'group'.
    """
    gt = Text(gt_label, font_size=14, color=gt_color)
    sym = MathTex(comparison_symbol, font_size=20, color=YELLOW)
    pred = Text(pred_label, font_size=14, color=pred_color)
    group = VGroup(gt, sym, pred).arrange(RIGHT, buff=0.12)
    return {"gt": gt, "symbol": sym, "pred": pred, "group": group}


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------

class Finetuning(Slide):
    def construct(self):

        # ===== Phase 1: Show the 3 sub-task rooms =====

        title = Text("Fine-tuning π₀ on reasoning-annotated data", font_size=26, color=WHITE)
        title.to_edge(UP, buff=0.35)

        self.next_slide("title")
        self.play(Write(title), run_time=0.6)
        self.wait(0.3)

        subtask_defs = [
            {"label": "reach for bowl", "obs": [1, 2], "act": [1, 2], "color": GREEN_C},
            {"label": "grasp bowl", "obs": [3, 4], "act": [3, 4], "color": YELLOW_C},
            {"label": "lift bowl from shelf", "obs": [5, 6], "act": [5, 6], "color": ORANGE},
        ]

        rooms = []
        for sd in subtask_defs:
            room = build_training_room(
                sd["label"], sd["obs"], sd["act"], sd["color"],
                width=3.6, height=2.6,
            )
            rooms.append(room)

        room_groups = VGroup(*[r["group"] for r in rooms])
        room_groups.arrange(RIGHT, buff=0.35)
        room_groups.move_to(UP * 0.6)

        for i, room in enumerate(rooms):
            self.next_slide(f"room-{i+1}")
            self.play(
                FadeIn(room["box"], shift=UP * 0.2),
                FadeIn(room["label"], shift=DOWN * 0.1),
                run_time=0.4,
            )
            self.wait(0.3)
            self.play(
                FadeIn(room["lang_row"], shift=UP * 0.1),
                FadeIn(room["obs_text"], shift=UP * 0.1),
                FadeIn(room["act_text"], shift=UP * 0.1),
                run_time=0.4,
            )
            self.wait(0.3)

        # ===== Phase 2: π₀ appears =====

        pi0 = build_pi0_icon()
        pi0.move_to(rooms[0]["box"].get_bottom() + DOWN * 1.0)

        self.next_slide("pi0-appears")
        self.play(FadeIn(pi0, shift=UP * 0.3), run_time=0.5)
        self.wait(0.3)

        # ===== Phase 3: π₀ processes each room =====

        for room_idx, (room, sd) in enumerate(zip(rooms, subtask_defs)):
            room_center_x = room["box"].get_center()[0]

            # Move π₀ under this room
            if room_idx > 0:
                self.next_slide(f"pi0-move-to-room-{room_idx+1}")
                self.play(
                    pi0.animate.move_to(
                        room["box"].get_bottom() + DOWN * 1.0
                    ),
                    run_time=0.6,
                )
                self.wait(0.3)

            # Arrow: observations flow down into π₀
            obs_arrow = Arrow(
                room["obs_text"].get_bottom(),
                pi0.get_top(),
                buff=0.1, color=BLUE_B, stroke_width=2.5,
            )

            self.next_slide(f"obs-input-{room_idx+1}")
            self.play(Create(obs_arrow), run_time=0.4)
            self.wait(0.3)

            # Flash π₀ to show processing
            self.next_slide(f"pi0-process-{room_idx+1}")
            flash = pi0[0].copy().set_fill(WHITE, opacity=0.3)
            self.play(FadeIn(flash, run_time=0.2))
            self.play(FadeOut(flash, run_time=0.2))
            self.wait(0.3)

            # π₀ outputs predicted description — show below π₀ on the left
            gt_desc = Text(f'ground truth: "{sd["label"]}"', font_size=16, color=sd["color"])
            desc_compare = Text("≈", font_size=22, color=YELLOW)
            pred_desc = Text(f'predicted: "{sd["label"]}"', font_size=16, color="#FF6B6B")
            desc_row = VGroup(gt_desc, desc_compare, pred_desc).arrange(RIGHT, buff=0.12)
            desc_row.next_to(pi0, DOWN, buff=0.35)

            desc_loss_label = Text("text loss", font_size=18, color=YELLOW)
            desc_loss_label.next_to(desc_compare, DOWN, buff=0.12)

            self.next_slide(f"pred-desc-{room_idx+1}")
            self.play(
                FadeIn(pred_desc, shift=LEFT * 0.2),
                FadeIn(gt_desc, shift=RIGHT * 0.2),
                FadeIn(desc_compare),
                run_time=0.5,
            )
            self.wait(0.3)

            self.next_slide(f"text-loss-{room_idx+1}")
            self.play(FadeIn(desc_loss_label, shift=UP * 0.1), run_time=0.3)
            self.wait(0.3)

            # π₀ outputs predicted actions — show below description row
            act_indices = ", ".join([f"a{i}" for i in sd["act"]])
            pred_act_indices = ", ".join([f"â{i}" for i in sd["act"]])
            gt_act = Text(f"ground truth: {{{act_indices}}}", font_size=16, color=GREEN_B)
            act_compare = Text("≈", font_size=22, color=YELLOW)
            pred_act = Text(f"predicted: {{{pred_act_indices}}}", font_size=16, color="#FF6B6B")
            act_row = VGroup(gt_act, act_compare, pred_act).arrange(RIGHT, buff=0.12)
            act_row.next_to(desc_row, DOWN, buff=0.25)

            act_loss_label = Text("flow matching loss", font_size=18, color=YELLOW)
            act_loss_label.next_to(act_compare, DOWN, buff=0.12)

            self.next_slide(f"pred-act-{room_idx+1}")
            self.play(
                FadeIn(pred_act, shift=LEFT * 0.2),
                FadeIn(gt_act, shift=RIGHT * 0.2),
                FadeIn(act_compare),
                run_time=0.5,
            )
            self.wait(0.3)

            self.next_slide(f"flow-loss-{room_idx+1}")
            self.play(FadeIn(act_loss_label, shift=UP * 0.1), run_time=0.3)
            self.wait(0.3)

            # Brief hold, then clear outputs before moving to next room
            self.next_slide(f"clear-outputs-{room_idx+1}")
            self.wait(0.5)
            self.play(
                FadeOut(obs_arrow),
                FadeOut(desc_row), FadeOut(desc_loss_label),
                FadeOut(act_row), FadeOut(act_loss_label),
                run_time=0.4,
            )
            self.wait(0.3)

        # ===== Phase 4: Final state =====

        self.next_slide("pi0-trained")
        trained_label = Text("π₀-reason (trained)", font_size=20, color=YELLOW)
        trained_label.next_to(pi0, DOWN, buff=0.3)
        self.play(
            FadeIn(trained_label, shift=UP * 0.15),
            pi0[0].animate.set_stroke(YELLOW, width=2.5),
            run_time=0.6,
        )
        self.wait(0.3)

        self.next_slide("final-hold")
        self.wait(1.5)

        self.next_slide("fade-out")
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
