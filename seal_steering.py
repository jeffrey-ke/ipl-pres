from manim import *
from manim_slides import Slide
import numpy as np
from annotation_pipeline import build_llm_icon


PI0_COLOR = "#A0A0A0"
SEAL_COLOR = "#E88A2A"
K = 5  # number of candidates to show


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def build_pi0_reason_icon(width=2.4, height=0.65):
    """Grey rounded rectangle representing the π₀-reason model."""
    rect = RoundedRectangle(
        width=width, height=height, corner_radius=0.15,
        fill_color=PI0_COLOR, fill_opacity=0.9,
        stroke_color=WHITE, stroke_width=1.5,
    )
    label = Text("π₀-reason", font_size=20, color=WHITE)
    label.move_to(rect)
    return VGroup(rect, label)


def build_candidate_box(index, width=1.0, height=0.5):
    """Small rounded rect representing one candidate action sequence â_k (green = actions)."""
    rect = RoundedRectangle(
        width=width, height=height, corner_radius=0.1,
        fill_color=GREEN_E, fill_opacity=0.4,
        stroke_color=GREEN_B, stroke_width=1.5,
    )
    label = MathTex(r"\{\hat{a}_{" + str(index) + r"}\}", font_size=20, color=GREEN_B)
    label.move_to(rect)
    return VGroup(rect, label)


def build_outcome_box(index, width=0.8, height=0.5):
    """Small rect representing the simulated outcome (observation) of candidate k."""
    rect = RoundedRectangle(
        width=width, height=height, corner_radius=0.1,
        fill_color=BLUE_E, fill_opacity=0.3,
        stroke_color=BLUE_B, stroke_width=1.5,
    )
    label = MathTex(r"\{o'_{" + str(index) + r"}\}", font_size=18, color=BLUE_B)
    label.move_to(rect)
    return VGroup(rect, label)


def build_score_badge(score_text, highlight=False):
    """Small badge showing a VLM alignment score."""
    color = YELLOW if highlight else GREY_B
    rect = RoundedRectangle(
        width=0.55, height=0.3, corner_radius=0.06,
        fill_color=YELLOW_E if highlight else GREY_E,
        fill_opacity=0.7 if highlight else 0.4,
        stroke_color=color, stroke_width=1.5 if highlight else 1.0,
    )
    label = Text(score_text, font_size=14, color=color, weight=BOLD if highlight else NORMAL)
    label.move_to(rect)
    return VGroup(rect, label)


def build_observation_icon(width=1.2, height=0.8):
    """Observation set in blue, consistent with finetuning.py."""
    rect = RoundedRectangle(
        width=width, height=height, corner_radius=0.1,
        fill_color=BLUE_E, fill_opacity=0.3,
        stroke_color=BLUE_B, stroke_width=1.5,
    )
    label = MathTex(r"\{o_t\}", font_size=22, color=BLUE_B)
    label.move_to(rect)
    return VGroup(rect, label)


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------

class SEALSteering(Slide):
    def construct(self):

        title = Text("Runtime Policy Steering", font_size=28, color=WHITE)
        title.to_edge(UP, buff=0.35)

        self.next_slide("title")
        self.play(Write(title), run_time=0.6)
        self.wait(0.3)

        # ===== Phase 1: Setup — observation + π₀-reason + plan =====

        obs_box = build_observation_icon()
        obs_box.move_to(LEFT * 4.5 + UP * 1.0)

        pi0 = build_pi0_reason_icon()
        pi0.move_to(LEFT * 1.5 + UP * 1.0)

        obs_arrow = Arrow(
            obs_box.get_right(), pi0.get_left(),
            buff=0.15, color=BLUE_B, stroke_width=2.5,
        )

        self.next_slide("observation")
        self.play(FadeIn(obs_box, shift=RIGHT * 0.2), run_time=0.5)
        self.wait(0.3)

        self.next_slide("pi0-reason")
        self.play(FadeIn(pi0, shift=RIGHT * 0.2), run_time=0.5)
        self.wait(0.3)

        self.next_slide("obs-to-pi0")
        self.play(Create(obs_arrow), run_time=0.4)
        self.wait(0.3)

        # π₀-reason outputs a textual plan
        plan_lines = [
            "Plans:",
            "1. reach for bowl",
            "2. grasp bowl",
            "3. lift bowl from shelf",
        ]
        plan_text = Text(
            "\n".join(plan_lines), font_size=14, color=WHITE,
            line_spacing=1.2,
        )
        plan_box = SurroundingRectangle(
            plan_text, buff=0.15, corner_radius=0.12,
            color=GREY_B, stroke_width=1.5,
            fill_color=GREY_E, fill_opacity=0.3,
        )
        plan_group = VGroup(plan_box, plan_text)
        plan_group.next_to(pi0, RIGHT, buff=0.5)

        think_label = Text("⟨think⟩", font_size=13, color=YELLOW)
        think_label.next_to(plan_box, UP, buff=0.06)

        plan_arrow = Arrow(
            pi0.get_right(), plan_box.get_left(),
            buff=0.15, color=GREY_B, stroke_width=2.5,
        )

        self.next_slide("plan-output")
        self.play(Create(plan_arrow), run_time=0.3)
        self.wait(0.3)
        self.play(
            FadeIn(plan_group, shift=RIGHT * 0.2),
            FadeIn(think_label, shift=DOWN * 0.1),
            run_time=0.5,
        )
        self.wait(0.3)

        # ===== Phase 2: Hypothesize — fan out K candidates =====

        phase_label = Text("Hypothesize", font_size=22, color=BLUE_B, weight=BOLD)
        phase_label.move_to(LEFT * 4.5 + DOWN * 0.4)

        self.next_slide("hypothesize-label")
        self.play(FadeIn(phase_label, shift=UP * 0.15), run_time=0.4)
        self.wait(0.3)

        candidates = []
        for i in range(1, K + 1):
            c = build_candidate_box(i)
            candidates.append(c)

        cand_group = VGroup(*candidates).arrange(RIGHT, buff=0.35)
        cand_group.move_to(DOWN * 1.2)

        # Arrows from π₀ down to each candidate
        cand_arrows = []
        for c in candidates:
            a = Arrow(
                pi0.get_bottom(), c.get_top(),
                buff=0.15, color=GREEN_B, stroke_width=1.5,
            )
            cand_arrows.append(a)

        self.next_slide("fan-out-candidates")
        self.play(
            LaggedStart(
                *[FadeIn(c, shift=DOWN * 0.2) for c in candidates],
                lag_ratio=0.1,
            ),
            LaggedStart(
                *[Create(a) for a in cand_arrows],
                lag_ratio=0.1,
            ),
            run_time=0.8,
        )
        self.wait(0.3)

        # ===== Phase 3: Predict — simulate each candidate =====

        predict_label = Text("Predict", font_size=22, color=GREEN_B, weight=BOLD)
        predict_label.move_to(phase_label.get_center())

        self.next_slide("predict-label")
        self.play(ReplacementTransform(phase_label, predict_label), run_time=0.4)
        self.wait(0.3)

        outcomes = []
        sim_arrows = []
        for i, c in enumerate(candidates):
            o = build_outcome_box(i + 1)
            o.next_to(c, DOWN, buff=0.5)
            outcomes.append(o)
            a = Arrow(
                c.get_bottom(), o.get_top(),
                buff=0.1, color=GREEN_B, stroke_width=1.5,
            )
            sim_arrows.append(a)

        self.next_slide("simulate-outcomes")
        self.play(
            LaggedStart(
                *[Create(a) for a in sim_arrows],
                lag_ratio=0.08,
            ),
            LaggedStart(
                *[FadeIn(o, shift=DOWN * 0.15) for o in outcomes],
                lag_ratio=0.08,
            ),
            run_time=0.7,
        )
        self.wait(0.3)

        # ===== Phase 4: Verify — VLM judge scores candidates =====

        verify_label = Text("Verify", font_size=22, color=YELLOW, weight=BOLD)
        verify_label.move_to(predict_label.get_center())

        self.next_slide("verify-label")
        self.play(ReplacementTransform(predict_label, verify_label), run_time=0.4)
        self.wait(0.3)

        # Gemini verifier (same style as data_generation.py)
        verifier = build_llm_icon("Gemini-2.5-Pro", fill_color=BLUE_D, width=2.4, height=0.55)
        verifier.move_to(RIGHT * 4.5 + DOWN * 1.2)

        self.next_slide("verifier-appears")
        self.play(FadeIn(verifier, shift=LEFT * 0.3), run_time=0.5)
        self.wait(0.3)

        # Show prompt to Gemini: "Which outcome matches the plan?"
        prompt_text = Text(
            '"Which outcome matches the plan?"',
            font_size=15, color=YELLOW,
        )
        prompt_box = SurroundingRectangle(
            prompt_text, buff=0.1, corner_radius=0.08,
            color=YELLOW, stroke_width=1.5,
            fill_color=YELLOW_E, fill_opacity=0.2,
        )
        prompt_group = VGroup(prompt_box, prompt_text)
        prompt_group.next_to(verifier, UP, buff=0.25)

        self.next_slide("verifier-prompt")
        self.play(FadeIn(prompt_group, shift=DOWN * 0.15), run_time=0.5)
        self.wait(0.3)

        # Arrow from "the plan" (word in prompt) to the plan box
        # Point from the prompt to the plan box on the left
        plan_ref_arrow = Arrow(
            prompt_box.get_left(), plan_box.get_right(),
            buff=0.15, color=YELLOW, stroke_width=1.5,
        )
        plan_highlight = SurroundingRectangle(
            plan_box, buff=0.06, corner_radius=0.1,
            color=YELLOW, stroke_width=2,
        )

        self.next_slide("arrow-to-plan")
        self.play(
            Create(plan_ref_arrow),
            Create(plan_highlight),
            run_time=0.5,
        )
        self.wait(0.3)

        # Brief hold, then fade prompt artifacts before showing scores
        self.next_slide("clear-prompt")
        self.play(
            FadeOut(prompt_group),
            FadeOut(plan_ref_arrow),
            FadeOut(plan_highlight),
            run_time=0.4,
        )
        self.wait(0.3)

        # Gemini gives binary scores (0 or 1)
        scores = ["0", "0", "0", "1", "0"]
        winner_idx = 3  # the one that gets a 1

        score_badges = []
        for i, (o, s) in enumerate(zip(outcomes, scores)):
            badge = build_score_badge(s, highlight=(i == winner_idx))
            badge.next_to(o, DOWN, buff=0.2)
            score_badges.append(badge)

        self.next_slide("scores-appear")
        self.play(
            LaggedStart(
                *[FadeIn(b, shift=UP * 0.1) for b in score_badges],
                lag_ratio=0.1,
            ),
            run_time=0.7,
        )
        self.wait(0.3)

        # Highlight winner
        winner_cand = candidates[winner_idx]
        winner_outcome = outcomes[winner_idx]
        winner_glow = SurroundingRectangle(
            VGroup(winner_cand, winner_outcome, score_badges[winner_idx]),
            buff=0.12, corner_radius=0.12,
            color=YELLOW, stroke_width=3,
        )

        self.next_slide("highlight-winner")
        self.play(Create(winner_glow), run_time=0.5)
        self.wait(0.3)

        # ===== Phase 5: Execute — winner selected =====

        execute_label = Text("Execute", font_size=22, color=SEAL_COLOR, weight=BOLD)
        execute_label.move_to(verify_label.get_center())

        self.next_slide("execute-label")
        self.play(ReplacementTransform(verify_label, execute_label), run_time=0.4)
        self.wait(0.3)

        # Fade out losers, verifier, scores, arrows
        loser_mobjects = []
        for i in range(K):
            if i != winner_idx:
                loser_mobjects.extend([
                    candidates[i], outcomes[i], score_badges[i],
                    cand_arrows[i], sim_arrows[i],
                ])
        loser_mobjects.extend([
            verifier, winner_glow,
            score_badges[winner_idx],
            cand_arrows[winner_idx], sim_arrows[winner_idx],
            outcomes[winner_idx],
        ])

        self.next_slide("fade-losers")
        self.play(
            *[FadeOut(m) for m in loser_mobjects],
            run_time=0.6,
        )
        self.wait(0.3)

        # Move winner to center-bottom
        execute_text = Text("→ execute on robot", font_size=18, color=SEAL_COLOR)

        self.next_slide("winner-execute")
        self.play(
            winner_cand.animate.move_to(DOWN * 1.5),
            run_time=0.5,
        )
        self.wait(0.3)
        execute_text.next_to(winner_cand, RIGHT, buff=0.3)
        self.play(FadeIn(execute_text, shift=LEFT * 0.2), run_time=0.4)
        self.wait(0.3)

        # ===== Phase 6: Wrap everything in SEAL container =====

        # Fade out execute artifacts, phase label
        self.next_slide("clear-for-seal")
        self.play(
            FadeOut(winner_cand), FadeOut(execute_text), FadeOut(execute_label),
            run_time=0.4,
        )
        self.wait(0.3)

        # Build a summary diagram: obs → π₀-reason → plan + K candidates → verify → execute
        # Compact representation
        summary_obs = build_observation_icon(width=0.9, height=0.6)
        summary_pi0 = build_pi0_reason_icon(width=1.8, height=0.5)
        summary_plan = Text("⟨think⟩", font_size=14, color=YELLOW)
        summary_fan = Text("K samples", font_size=13, color=BLUE_B)
        summary_sim = Text("simulate", font_size=13, color=GREEN_B)
        summary_verify = Text("VLM verify", font_size=13, color=BLUE_D)
        summary_exec = Text("execute", font_size=13, color=SEAL_COLOR)

        summary_arrows = []
        summary_items = [summary_obs, summary_pi0, summary_plan, summary_fan, summary_sim, summary_verify, summary_exec]
        summary_group = VGroup(*summary_items).arrange(RIGHT, buff=0.3)
        summary_group.move_to(ORIGIN)

        for i in range(len(summary_items) - 1):
            a = Arrow(
                summary_items[i].get_right(), summary_items[i + 1].get_left(),
                buff=0.05, color=WHITE, stroke_width=1.5,
                max_tip_length_to_length_ratio=0.2,
            )
            summary_arrows.append(a)

        # SEAL container around everything
        inner_for_seal = VGroup(summary_group, *summary_arrows)
        seal_box = SurroundingRectangle(
            inner_for_seal, buff=0.3, corner_radius=0.2,
            color=SEAL_COLOR, stroke_width=3,
            fill_color=SEAL_COLOR, fill_opacity=0.08,
        )
        seal_label = Text("SEAL", font_size=30, color=SEAL_COLOR, weight=BOLD)
        seal_label.next_to(seal_box, UP, buff=0.12)

        # Fade out old scene elements, bring in summary
        self.next_slide("transition-to-seal")
        self.play(
            FadeOut(obs_box), FadeOut(pi0), FadeOut(obs_arrow),
            FadeOut(plan_arrow), FadeOut(plan_group), FadeOut(think_label),
            run_time=0.5,
        )
        self.wait(0.3)

        self.next_slide("seal-summary")
        self.play(
            LaggedStart(
                *[FadeIn(item, shift=RIGHT * 0.1) for item in summary_items],
                lag_ratio=0.08,
            ),
            LaggedStart(
                *[Create(a) for a in summary_arrows],
                lag_ratio=0.08,
            ),
            run_time=0.8,
        )
        self.wait(0.3)

        self.next_slide("seal-container")
        self.play(
            Create(seal_box),
            FadeIn(seal_label, shift=DOWN * 0.1),
            run_time=0.7,
        )
        self.wait(0.3)

        # Final hold
        self.next_slide("final-hold")
        self.wait(1.5)

        self.next_slide("fade-out")
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
