"""Generates the branded 11-slide Innodata AI Hackathon submission PowerPoint deck & PDF."""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

from vtf.fonts import get_font

TEMPLATE_PDF = Path("docs/Innodata _ IDEA SUBMISSION - Google Slides.pdf")
ASSETS_DIR = Path("docs/assets")
OUT_PPTX = Path("docs/NitroKnight_Visual_Task_Factory_Submission.pptx")
OUT_PDF = Path("docs/NitroKnight_Visual_Task_Factory_Submission.pdf")

NAVY = RGBColor(15, 23, 42)
SLATE = RGBColor(51, 65, 85)
BLUE = RGBColor(37, 99, 235)
TEAL = RGBColor(13, 148, 136)
LIGHT_BG = RGBColor(248, 250, 252)
BORDER = RGBColor(203, 213, 225)
CARD_BLUE = RGBColor(239, 246, 255)
CARD_GREEN = RGBColor(236, 253, 245)

PX_PER_IN = 192  # 10.0 in x 5.625 in -> 1920 x 1080


@dataclass(frozen=True)
class _BulletBlock:
    left: float
    top: float
    width: float
    height: float
    items: list[tuple[str, str]]
    font_pt: float = 11.0


@dataclass(frozen=True)
class _CardBlock:
    left: float
    top: float
    width: float
    height: float
    title: str
    body: str
    fill: tuple[int, int, int]
    accent: tuple[int, int, int]


@dataclass(frozen=True)
class _ImageBlock:
    path: Path
    left: float
    top: float
    max_w: float
    max_h: float


@dataclass(frozen=True)
class _SlideSpec:
    kind: str  # "cover" | "content" | "thankyou"
    title: str = ""
    bullets: _BulletBlock | None = None
    cards: tuple[_CardBlock, ...] = ()
    images: tuple[_ImageBlock, ...] = ()


def _slide_specs() -> list[_SlideSpec]:
    """Single source of truth for both the PPTX and high-DPI PDF submission decks."""
    c_blue = (239, 246, 255)
    c_green = (236, 253, 245)
    a_blue = (37, 99, 235)
    a_teal = (13, 148, 136)

    return [
        _SlideSpec(kind="cover"),
        _SlideSpec(
            kind="content",
            title="Brief about the Idea",
            bullets=_BulletBlock(
                0.45,
                1.25,
                9.1,
                1.45,
                [
                    (
                        "What We Built",
                        "Visual Task Factory (VTF) — a reusable, deterministic pipeline that synthesizes diverse visual reasoning tasks, verifies answers against pixel-level scene manifests, and diagnoses where multimodal AI succeeds or struggles.",
                    ),
                    (
                        "Spec-First Ground Truth",
                        "Generates PNG images, JSON specs, symbolic solver traces, and counterfactual visual twins from seeds — never hardcoded static examples.",
                    ),
                ],
                font_pt=12.0,
            ),
            cards=(
                _CardBlock(0.45, 2.85, 2.9, 2.2, "5 Families + Perturbations", "Charts, Spatial/Occlusion, 5-Pin Circuits/DAGs, Redacted Docs & Floorplans/Gauges (+ Scan-Tilt & Noise tests).", c_blue, a_blue),
                _CardBlock(3.55, 2.85, 2.9, 2.2, "5-Gate + Blind LLM + Scale", "Verifies bounds, overlap, grounding, solver parity, Ollama Mistral blind audit (0%) & 150/150 scale zero collisions.", c_green, a_teal),
                _CardBlock(6.65, 2.85, 2.9, 2.2, "4-Tier VLM + Abstention", "0-error 30/30 runs: Mistral (0%) -> Qwen2.5-VL 3B (56.7%) -> Flash-Lite (83.3%) -> Flash (96.7%) + Wilson CI.", c_blue, a_blue),
            ),
        ),
        _SlideSpec(
            kind="content",
            title="Opportunity, Differentiation & USP",
            bullets=_BulletBlock(
                0.45,
                1.22,
                9.1,
                2.45,
                [
                    ("Problem With Existing Benchmarks", "Static datasets (VQA v2, ChartQA, CLEVR) suffer from memorization, text-only priors, clean-only bias, and guessing on redacted docs."),
                    ("Zero Diffusion Hallucination", "Programmatic Matplotlib/Pillow synthesis + bbox-aware scan/noise perturbations keep ground truth exact under degradation."),
                    ("Counterfactual Twins + Redacted Abstention", "Every task emits an answer-flipping twin (*_cf) plus black-redacted audits expecting CANNOT_DETERMINE (0% VLM hallucination)."),
                    ("Empirical 4-Tier Capability Ladder", "Blind regex (10.0%) & Ollama Mistral (0.0%) < Qwen2.5-VL 3B (56.7%) < Flash-Lite (83.3%) < Flash (96.7%, 29/30) < Oracle (100%)."),
                ],
                font_pt=10.6,
            ),
            cards=(
                _CardBlock(0.45, 3.85, 4.4, 1.25, "150/150 Factory Scale Proof", "Generates 150 valid tasks (75 pairs) in 9.16s (16.37 tasks/sec) with 100% pass rate & 0 SHA-256 collisions.", c_green, a_teal),
                _CardBlock(5.15, 3.85, 4.4, 1.25, "Green CI, Docker & Mutation Proof", "GitHub Actions CI (verify + Docker container build/run passing), 25/25 pytest checks & 9/9 mutants killed.", c_blue, a_blue),
            ),
        ),
        _SlideSpec(
            kind="content",
            title="Key Features & Meaningful Variation (5 Visual Families)",
            bullets=_BulletBlock(
                0.45,
                1.25,
                3.9,
                3.85,
                [
                    ("1. Charts", "OCR-proof unlabeled visual gap charts, grouped, stacked, line & dual-axis combo."),
                    ("2. Spatial & Occlusion", "Warehouse inventory racks & CLEVR 2D scenes with z-order depth tests."),
                    ("3. Logic & Flow", "5-input dense wire-crossing schematics w/ bridge arcs, faults & flow DAGs."),
                    ("4. Invoices & Redacted", "Cross-column discrepancy auditing + redacted CANNOT_DETERMINE abstention."),
                    ("5. Blueprints & Gauges", "Floorplan room dimensions, doorway shortest-path hops & analog dial needles."),
                ],
                font_pt=10.0,
            ),
            images=(_ImageBlock(ASSETS_DIR / "families_showcase.png", 4.45, 1.18, 5.2, 4.0),),
        ),
        _SlideSpec(
            kind="content",
            title="Process Flow & Empirical Model Failure Insights",
            bullets=_BulletBlock(
                0.45,
                1.15,
                9.1,
                1.45,
                [
                    ("End-to-End Flow", "Seeded Spec -> Render/Perturb + Manifest -> Solver -> 5-Gate Validator -> Twins -> VLM Eval -> MD/JSON/HTML + Wilson CI."),
                    ("Blind Audits & Open-Weights VLM", "Mistral-7B blind LLM scores 0.0%; local Qwen2.5-VL 3B hits 56.7% (100% Charts & Abstention, but 33% Circuits & Blueprints)."),
                    ("Gemini 3.5 Flash-Lite (30/30, 0 Errors)", "83.3% overall (73.3% CF, 0% hallucination): 100% Charts/Spatial/Docs, 66.7% Blueprints (door hops) & 50.0% Circuits."),
                    ("Gemini 3.5 Flash (30/30, 0 Errors)", "96.7% overall (93.3% CF, 100% Blueprints & Docs): yet ALL 3 real VLMs STILL failed 5-pin crossing schematic s294_cf (D/C/B vs E)!"),
                ],
                font_pt=9.4,
            ),
            images=(
                _ImageBlock(ASSETS_DIR / "model_failure_breakdown.png", 0.40, 2.66, 4.55, 2.52),
                _ImageBlock(ASSETS_DIR / "failure_spotlight.png", 5.05, 2.66, 4.55, 2.52),
            ),
        ),
        _SlideSpec(
            kind="content",
            title="Studio UI 2.0: Live Probe, SVG Grounding, Twin Diff & Failure Filter",
            images=(_ImageBlock(ASSETS_DIR / "studio_ui_screenshot.png", 0.45, 1.15, 9.1, 4.08),),
        ),
        _SlideSpec(
            kind="content",
            title="Architecture Diagram of the Proposed Solution",
            images=(_ImageBlock(ASSETS_DIR / "architecture_diagram.png", 0.35, 1.18, 9.3, 4.05),),
        ),
        _SlideSpec(
            kind="content",
            title="Technologies Used in the Solution",
            cards=(
                _CardBlock(0.45, 1.28, 4.4, 1.8, "Synthesis, Perturbations & BBoxes", "Python 3.12, Pydantic v2, Matplotlib/Pillow, NumPy, deterministic `scan_tilt` & `low_contrast_jpeg` perturbations preserving manifests.", c_blue, a_blue),
                _CardBlock(5.15, 1.28, 4.4, 1.8, "Validation, Audits & 150-Task Scale", "5-Gate Validator, Ollama `mistral:latest` blind audit, 25 pytest tests, 9/9 mutants killed & 150-task zero-collision stress suite.", c_green, a_teal),
                _CardBlock(0.45, 3.28, 4.4, 1.8, "4-Tier VLM Harness & Statistics", "JSONL cache, Gemini Flash/Lite + Ollama Vision (`qwen2.5vl:3b`), Attempted Acc, 95% Wilson CI, Failure Taxonomy & HTML reports.", c_green, a_teal),
                _CardBlock(5.15, 3.28, 4.4, 1.8, "Studio UI 2.0, CLI & Docker CI", "FastAPI Studio (`/report`, Live Single-Task Probe, `VLM Failures Only`, Twin Diff), `vtf` CLI & GitHub Actions Docker CI.", c_blue, a_blue),
            ),
        ),
        _SlideSpec(
            kind="content",
            title="Cost, Capability Ladder & Robustness Telemetry",
            bullets=_BulletBlock(
                0.45,
                1.15,
                9.1,
                1.40,
                [
                    ("Zero-Cost Generation & Audits ($0)", "150 tasks generated in 9.16s (16.4 tasks/s, 0 collisions) + local Ollama Mistral-7B & Qwen2.5-VL 3B ($0 API cost)."),
                    ("Free-Tier Prototyping + Scaling", "Completed 0-error 30/30 runs on Qwen2.5-VL 3B (56.7%), Flash-Lite (83.3%) & Flash (96.7%); cache scales cleanly at large N."),
                    ("Perturbation Robustness Sweep", "Flash-Lite holds 70.0% on Scan Tilt (+/-2 deg, Q76) and drops to 60.0% on Low-Contrast Noisy JPEG (Q38) on DAG edges."),
                ],
                font_pt=9.6,
            ),
            images=(
                _ImageBlock(ASSETS_DIR / "validation_and_baselines.png", 0.35, 2.62, 4.65, 2.55),
                _ImageBlock(ASSETS_DIR / "robustness_and_scale.png", 5.05, 2.62, 4.60, 2.55),
            ),
        ),
        _SlideSpec(
            kind="content",
            title="Deliverables & Validation Evidence Summary",
            bullets=_BulletBlock(
                0.45,
                1.25,
                9.1,
                3.9,
                [
                    ("Runnable Code, Docker & Passing CI", "Public repo (`github.com/anishkarak4-ux/NitroKnight`) with `Dockerfile` + GitHub Actions CI (`verify` + `docker` build/run jobs)."),
                    ("Sample Outputs (`samples/demo_suite`)", "30 validated tasks across 5 families x 3 tiers + `benchmark_report.{md,json,html}`, `scale_report.json` (150 tasks) & `robustness_report.json`."),
                    ("Validation & Mutation Evidence", "25/25 pytest tests pass; 30/30 + 150/150 scale tasks pass 5-gate validation; 9/9 mutants killed (`mutation_report.json`)."),
                    ("7-Model Zero-Error Findings", "Mistral Blind (0.0%) < Qwen2.5-VL 3B (56.7%) < Flash-Lite (83.3%) < Flash (96.7%) < Oracle (100%), 0 API errors + Wilson 95% CI."),
                    ("Technical Explanation & Demo Video", "`docs/ARCHITECTURE.md`, `docs/VALIDATION_EVIDENCE.md`, `docs/DEMO_SCRIPT.md`, & `NitroKnight_Visual_Task_Factory_Demo.mp4`."),
                ],
                font_pt=10.2,
            ),
        ),
        _SlideSpec(kind="thankyou"),
    ]


def _extract_clean_backgrounds() -> tuple[bytes, bytes, bytes]:
    """Render official slide backgrounds from template PDF with placeholder text masked out."""
    doc = pymupdf.open(TEMPLATE_PDF)

    def _render_page(idx: int, mask_box: tuple[float, float, float, float] | None = None) -> bytes:
        page = doc[idx]
        zoom = 1920.0 / 720.0  # exact 1920 x 1080 16:9 pixels
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        im = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
        if mask_box is not None:
            draw = ImageDraw.Draw(im)
            x0, y0, x1, y1 = [int(v * zoom) for v in mask_box]
            draw.rectangle([x0, y0, x1, y1], fill="#FFFFFF")
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        return buf.getvalue()

    cover_bg = _render_page(0, mask_box=(20, 245, 700, 382))
    content_bg = _render_page(6, mask_box=(15, 55, 705, 385))
    thankyou_bg = _render_page(10, mask_box=None)
    doc.close()
    return cover_bg, content_bg, thankyou_bg


def _add_bg(slide, img_bytes: bytes, w: Inches, h: Inches) -> None:
    slide.shapes.add_picture(io.BytesIO(img_bytes), Inches(0), Inches(0), width=w, height=h)


def _add_title(slide, text: str) -> None:
    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.68), Inches(9.1), Inches(0.45))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.name = "DejaVu Sans"
    r.font.size = Pt(20)
    r.font.bold = True
    r.font.color.rgb = NAVY


def _add_bullets(slide, blk: _BulletBlock) -> None:
    tb = slide.shapes.add_textbox(Inches(blk.left), Inches(blk.top), Inches(blk.width), Inches(blk.height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for idx, (lead, body) in enumerate(blk.items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(7)
        r1 = p.add_run()
        r1.text = f"• {lead}: " if lead else "• "
        r1.font.name = "DejaVu Sans"
        r1.font.size = Pt(blk.font_pt)
        r1.font.bold = True
        r1.font.color.rgb = NAVY

        r2 = p.add_run()
        r2.text = body
        r2.font.name = "DejaVu Sans"
        r2.font.size = Pt(blk.font_pt)
        r2.font.color.rgb = SLATE


def _add_card(slide, card: _CardBlock) -> None:
    rect = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(card.left), Inches(card.top), Inches(card.width), Inches(card.height)
    )
    rect.fill.solid()
    rect.fill.fore_color.rgb = RGBColor(*card.fill)
    rect.line.color.rgb = BORDER
    rect.line.width = Pt(1.0)
    tf = rect.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.12)

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(5)
    r0 = p0.add_run()
    r0.text = card.title
    r0.font.name = "DejaVu Sans"
    r0.font.size = Pt(12.5)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(*card.accent)

    p1 = tf.add_paragraph()
    r1 = p1.add_run()
    r1.text = card.body
    r1.font.name = "DejaVu Sans"
    r1.font.size = Pt(10.5)
    r1.font.color.rgb = SLATE


def _fit_picture(slide, img_blk: _ImageBlock) -> None:
    with Image.open(img_blk.path) as im:
        iw, ih = im.size
    ratio = min(img_blk.max_w / iw, img_blk.max_h / ih)
    pw, ph = iw * ratio, ih * ratio
    x = img_blk.left + (img_blk.max_w - pw) / 2
    y = img_blk.top + (img_blk.max_h - ph) / 2
    slide.shapes.add_picture(str(img_blk.path), Inches(x), Inches(y), width=Inches(pw), height=Inches(ph))


def _wrap_tokens(draw: ImageDraw.ImageDraw, tokens: list[tuple[str, object, tuple[int, int, int]]], max_w: int, line_h: int) -> list[list[tuple[str, object, tuple[int, int, int]]]]:
    lines: list[list[tuple[str, object, tuple[int, int, int]]]] = [[]]
    cur_w = 0
    for txt, fnt, col in tokens:
        words = txt.split(" ")
        for wi, w in enumerate(words):
            piece = w + (" " if wi < len(words) - 1 else "")
            if not piece:
                continue
            pw = draw.textlength(piece, font=fnt)
            if cur_w + pw > max_w and lines[-1]:
                lines.append([])
                cur_w = 0
            lines[-1].append((piece, fnt, col))
            cur_w += pw
    return lines


def _render_slide_png(
    spec: _SlideSpec,
    bg_bytes: bytes,
    out_png: Path,
) -> Path:
    im = Image.open(io.BytesIO(bg_bytes)).convert("RGB")
    draw = ImageDraw.Draw(im)

    if spec.kind == "cover":
        y = int(3.40 * PX_PER_IN)
        fnt_b = get_font(int(15 * PX_PER_IN / 72), bold=True)
        fnt_r = get_font(int(15 * PX_PER_IN / 72), bold=False)
        rows = [
            ("Team Name : ", "NitroKnight", (51, 65, 85)),
            ("Team Leader : ", "Anish Karak", (51, 65, 85)),
            ("Team Members : ", "Akash Ghosh, Kanishk Das  (3 Members)", (51, 65, 85)),
            ("Problem Statement : ", "Challenge 02 — Visual Task Factory", (37, 99, 235)),
        ]
        x0 = int(0.5 * PX_PER_IN)
        for k, v, vcol in rows:
            draw.text((x0, y), k, fill=(15, 23, 42), font=fnt_b)
            kw = draw.textlength(k, font=fnt_b)
            draw.text((x0 + kw, y), v, fill=vcol, font=fnt_r)
            y += int(0.42 * PX_PER_IN)

    elif spec.kind == "content":
        t_pt = 20
        title_f = get_font(int(t_pt * PX_PER_IN / 72), bold=True)
        max_tw = int(9.1 * PX_PER_IN)
        while t_pt > 14 and draw.textlength(spec.title, font=title_f) > max_tw:
            t_pt -= 1
            title_f = get_font(int(t_pt * PX_PER_IN / 72), bold=True)
        draw.text((int(0.45 * PX_PER_IN), int(0.68 * PX_PER_IN)), spec.title, fill=(15, 23, 42), font=title_f)

        if spec.bullets:
            blk = spec.bullets
            f_px = int(blk.font_pt * PX_PER_IN / 72)
            fb = get_font(f_px, bold=True)
            fr = get_font(f_px, bold=False)
            line_h = int(f_px * 1.32)
            cur_y = int(blk.top * PX_PER_IN)
            x0 = int(blk.left * PX_PER_IN)
            max_w = int(blk.width * PX_PER_IN)
            for lead, body in blk.items:
                toks = [(f"• {lead}: ", fb, (15, 23, 42)), (body, fr, (51, 65, 85))]
                wrapped = _wrap_tokens(draw, toks, max_w, line_h)
                for line in wrapped:
                    cx = x0
                    for seg, fnt, col in line:
                        draw.text((cx, cur_y), seg, fill=col, font=fnt)
                        cx += draw.textlength(seg, font=fnt)
                    cur_y += line_h
                cur_y += int(f_px * 0.38)

        for card in spec.cards:
            x0, y0 = int(card.left * PX_PER_IN), int(card.top * PX_PER_IN)
            x1, y1 = int((card.left + card.width) * PX_PER_IN), int((card.top + card.height) * PX_PER_IN)
            draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=card.fill, outline=(203, 213, 225), width=2)
            ft = get_font(int(12.5 * PX_PER_IN / 72), bold=True)
            fb = get_font(int(10.5 * PX_PER_IN / 72), bold=False)
            pad = int(0.14 * PX_PER_IN)
            draw.text((x0 + pad, y0 + pad), card.title, fill=card.accent, font=ft)
            body_lines = _wrap_tokens(draw, [(card.body, fb, (51, 65, 85))], (x1 - x0) - 2 * pad, int(10.5 * PX_PER_IN / 72 * 1.35))
            cy = y0 + pad + int(0.32 * PX_PER_IN)
            for line in body_lines:
                cx = x0 + pad
                for seg, fnt, col in line:
                    draw.text((cx, cy), seg, fill=col, font=fnt)
                    cx += draw.textlength(seg, font=fnt)
                cy += int(10.5 * PX_PER_IN / 72 * 1.35)

        for img_blk in spec.images:
            with Image.open(img_blk.path) as pic:
                rgb = pic.convert("RGB")
                mw, mh = int(img_blk.max_w * PX_PER_IN), int(img_blk.max_h * PX_PER_IN)
                scale = min(mw / rgb.width, mh / rgb.height)
                nw, nh = max(1, int(round(rgb.width * scale))), max(1, int(round(rgb.height * scale)))
                resized = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
                px = int(img_blk.left * PX_PER_IN) + (mw - nw) // 2
                py = int(img_blk.top * PX_PER_IN) + (mh - nh) // 2
                im.paste(resized, (px, py))

    else:
        fnt = get_font(int(10.5 * PX_PER_IN / 72), bold=True)
        txt = "Team NitroKnight: Anish Karak, Akash Ghosh, Kanishk Das  |  github.com/anishkarak4-ux/NitroKnight"
        draw.text((int(0.65 * PX_PER_IN), int(4.78 * PX_PER_IN)), txt, fill=(226, 232, 240), font=fnt)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png)
    return out_png


def render_slide_pngs(out_dir: Path) -> list[Path]:
    """Render all 11 submission slides as exact 1920x1080 PNG images."""
    cover_bg, content_bg, thankyou_bg = _extract_clean_backgrounds()
    bg_map = {"cover": cover_bg, "content": content_bg, "thankyou": thankyou_bg}
    paths: list[Path] = []
    for idx, spec in enumerate(_slide_specs(), 1):
        out_png = out_dir / f"slide_{idx:02d}.png"
        paths.append(_render_slide_png(spec, bg_map[spec.kind], out_png))
    return paths


def _export_pdf_from_slide_images(
    slide_pngs: list[Path],
    out_pdf: Path,
    max_bytes: int = 4_500_000,
) -> Path:
    """Bundle rendered 16:9 slide images into a crisp submission PDF under Hack2Skill's 5 MB cap."""
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    for quality in (90, 84, 78):
        pdf = pymupdf.open()
        for p in slide_pngs:
            with Image.open(p) as im:
                pw, ph = im.size
                buf = io.BytesIO()
                im.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True, subsampling=0)
            page = pdf.new_page(width=720, height=int(720 * ph / pw))
            page.insert_image(page.rect, stream=buf.getvalue())
        pdf.save(str(out_pdf), deflate=True, garbage=4)
        pdf.close()
        if out_pdf.stat().st_size <= max_bytes:
            break
    return out_pdf


def build_submission_deck(
    out_path: Path = OUT_PPTX,
    out_pdf: Path | None = OUT_PDF,
    png_dir: Path | None = None,
) -> Path:
    cover_bg, content_bg, thankyou_bg = _extract_clean_backgrounds()
    bg_map = {"cover": cover_bg, "content": content_bg, "thankyou": thankyou_bg}
    prs = Presentation()
    prs.slide_width = Inches(10.0)
    prs.slide_height = Inches(5.625)
    blank = prs.slide_layouts[6]
    w, h = prs.slide_width, prs.slide_height

    specs = _slide_specs()
    for spec in specs:
        slide = prs.slides.add_slide(blank)
        _add_bg(slide, bg_map[spec.kind], w, h)
        if spec.kind == "cover":
            tb = slide.shapes.add_textbox(Inches(0.5), Inches(3.40), Inches(9.0), Inches(1.90))
            tf = tb.text_frame
            tf.word_wrap = True
            for idx, (k, v) in enumerate([
                ("Team Name : ", "NitroKnight"),
                ("Team Leader : ", "Anish Karak"),
                ("Team Members : ", "Akash Ghosh, Kanishk Das  (3 Members)"),
                ("Problem Statement : ", "Challenge 02 — Visual Task Factory"),
            ]):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                p.space_after = Pt(6)
                rk = p.add_run()
                rk.text = k
                rk.font.name = "DejaVu Sans"
                rk.font.size = Pt(15)
                rk.font.bold = True
                rk.font.color.rgb = NAVY
                rv = p.add_run()
                rv.text = v
                rv.font.name = "DejaVu Sans"
                rv.font.size = Pt(15)
                rv.font.color.rgb = BLUE if idx == 3 else SLATE
        elif spec.kind == "content":
            _add_title(slide, spec.title)
            if spec.bullets:
                _add_bullets(slide, spec.bullets)
            for card in spec.cards:
                _add_card(slide, card)
            for img_blk in spec.images:
                _fit_picture(slide, img_blk)
        else:
            tb11 = slide.shapes.add_textbox(Inches(0.65), Inches(4.78), Inches(8.8), Inches(0.45))
            tf11 = tb11.text_frame
            p11 = tf11.paragraphs[0]
            p11.alignment = PP_ALIGN.LEFT
            r11 = p11.add_run()
            r11.text = "Team NitroKnight: Anish Karak, Akash Ghosh, Kanishk Das  |  github.com/anishkarak4-ux/NitroKnight"
            r11.font.name = "DejaVu Sans"
            r11.font.size = Pt(10.5)
            r11.font.bold = True
            r11.font.color.rgb = RGBColor(226, 232, 240)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))

    if out_pdf is not None or png_dir is not None:
        import tempfile

        if png_dir is not None:
            slide_pngs = render_slide_pngs(png_dir)
            if out_pdf is not None:
                _export_pdf_from_slide_images(slide_pngs, out_pdf)
        else:
            with tempfile.TemporaryDirectory(prefix="vtf_slides_") as tmp:
                slide_pngs = render_slide_pngs(Path(tmp))
                assert out_pdf is not None
                _export_pdf_from_slide_images(slide_pngs, out_pdf)

    return out_path


if __name__ == "__main__":
    p = build_submission_deck()
    print(f"Generated {p} & {OUT_PDF}")
