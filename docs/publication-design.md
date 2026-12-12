# QuantBench — Publication Design Specification

## Design direction

Produce a compact Russian-language scientific technical report combining the restrained single-column composition of NVIDIA Research technical reports, the modern scientific figure design of Meta FAIR, and the quantitative reporting conventions of Google DeepMind.

Aim for contemporary research-publication quality rather than a conventional student report or a product brochure. Do not reproduce corporate branding.

## Page architecture

- A4; horizontal margins 24 mm; vertical margins 23 mm.
- Single-column composition with a 162 mm content width.
- No separate decorative cover or table of contents unless institutionally required.
- Left-aligned title, compact author metadata, abstract, and introduction on the first page.
- Restrained running headers, 0.5 pt separator rules, and unobtrusive page numbering.
- Maintain consistent vertical rhythm and balanced page composition.
- Avoid isolated headings, widows, orphans, unnecessarily empty pages, and detached captions.

## Typography

- Inter: headings, metadata, figures, numeric tables, and running headers.
- STIX Two Text: prose, abstract, captions, and references.
- STIX Two Math: equations.
- JetBrains Mono: code and technical identifiers.

Type scale:

| Element | Size |
|---|---:|
| Title | 24 pt |
| Subtitle | 12 pt |
| Metadata | 10 pt |
| Section headings | 14 pt |
| Subsection headings | 11.5 pt |
| Body | 11 pt |
| Body baseline spacing | 14 pt |
| Abstract | 10.5 pt |
| Tables | 10 pt |
| Captions and references | 9.5 pt |
| Figure labels | 9–10.5 pt |
| Running headers | 8.5 pt |

Use semibold headings, regular prose, tabular numerals for quantitative comparisons, and correct Russian hyphenation and punctuation. Verify actual line length, aiming for approximately 75–90 characters where practical.

Use 5 pt paragraph separation, 18/7 pt spacing around primary headings, and 12/5 pt around secondary headings as default spacing targets. Adjust locally only when necessary for pagination and readability.

## Color system

| Role | Color |
|---|---|
| Background | #FFFFFF |
| Primary text | #181B20 |
| Secondary text | #526174 |
| Rules | #D1D5DB |
| Accent and links | #245B91 |
| Abstract background | #F2F5F8 |
| FP16 | #94A3B8 |
| INT8 | #3973AC |
| NF4 | #238B82 |

Use accent color sparingly. Keep prose and figure labels dark. Configuration colors encode experimental conditions, not subjective judgments.

Supplement colors with direct labels, marker shapes, or distinct fill treatments. Ensure figures remain interpretable in grayscale.

Avoid gradients, shadows, rounded cards, decorative icons, and unnecessary colored containers.

## Scientific figures

Create one coherent primary multi-panel figure:

- **A — GPU memory:** grouped loaded and peak allocated memory, full content width, zero-based vertical axis.
- **B — Relative perplexity:** signed percentage change against FP16, visible zero reference.
- **C — Memory–quality trade-off:** peak allocated memory versus absolute perplexity, directly labeled configuration points.

Prefer A spanning the full width, with B and C arranged beneath it in two balanced columns. Stack panels vertically if required for legibility.

Use consistent configuration colors and marker shapes: FP16 circle, INT8 square, NF4 diamond. Distinguish loaded and peak memory by fill treatment.

Use concise sentence-case titles, aligned panel identifiers, explicit units, restrained axes, and minimal gridlines. Do not interpolate between discrete configurations or invent uncertainty estimates.

Export vector SVG and PDF artwork and PNG copies at a minimum of 300 dpi at intended placement size. Verify text legibility at final document scale.

## Tables and equations

Use booktabs-style tables with configurations as columns and metrics as rows. Align numerical values, apply consistent precision, define units and metric direction, and explicitly identify the FP16 baseline.

Place table captions above tables and figure captions below figures. Use self-contained explanatory captions and automatic cross-references.

Number important equations and define their variables. Preserve selectable text and mathematical notation.

## Document structure

Abstract; Introduction; Background; Methodology; Results; Discussion; Limitations; Conclusion; References; Reproducibility appendix.

Prioritize substantive research content over document length. Avoid redundant sections and generic introductory material.

## Implementation and evidence integrity

Use Typst for PDF typesetting. Separate styling, report content, validated experimental data, and generated scientific figures.

Reuse existing benchmark validation and metric calculations. Derive every quantitative table, figure, and numerical claim from the same validated full-run records. Preserve the experiment protocol and raw evidence.

Pin the publication toolchain and font versions. Keep references machine-readable and use automatic numbering and cross-references.

When validated GPU results are unavailable, explicitly mark the document as an incomplete research draft. Do not substitute smoke tests or synthetic measurements.

## Visual acceptance criteria

Verify the rendered PDF, not merely its source:

- Correct A4 geometry and embedded fonts.
- Cyrillic rendering without unintended font substitution.
- Consistent typographic hierarchy and vertical rhythm.
- Legible formulas, figures, tables, and references.
- Balanced pagination without clipping or collisions.
- Grayscale interpretability of scientific figures.
- Consistency between all numerical claims and validated raw measurements.

Inspect every page at normal reading scale and representative detailed views. Correct visual defects before release.

Institutional formatting requirements take precedence over this specification.
