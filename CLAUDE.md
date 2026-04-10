# CLAUDE.md

Sandbox repo for creating Manim animations for a paper presentation.

## Paper

The paper being presented is "Do What You Say" (SEAL). A section-by-section summary with equation numbers and a figure index lives at:

```
paper_summary.md    — section-by-section index with equation numbers
figures_summary.md  — figure-by-figure visual descriptions and captions
```

Read these before creating animations to understand what needs to be visualized.

## Manim Reference

The local Manim fork lives at `/Users/jke/repo/manim/`. Its `CLAUDE.md` contains the full API reference (module layout, mobject hierarchy, animation patterns, rendering pipeline).

```
/Users/jke/repo/manim/CLAUDE.md
```

**IMPORTANT: You MUST read `/Users/jke/repo/manim/CLAUDE.md` before EVERY edit to any animation code (`.py` files containing Manim scenes). No exceptions. Do not rely on memory of its contents from earlier in the conversation — re-read it each time.**

## Commands

```bash
# Render a scene (low quality, preview)
manim -p -ql <file>.py SceneName

# Render high quality
manim -p -qh <file>.py SceneName

# Render with OpenGL (GPU, interactive)
manim --renderer=opengl -p -ql <file>.py SceneName
```
