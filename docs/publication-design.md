# QuantBench — Publication Design Specification

## Template

Use the local Russian adaptation of [Arkheion 0.1.2](https://typst.app/universe/package/arkheion/0.1.2/), by Manuel Goulão (MIT). Its centered title between two rules, inset unboxed abstract, single-column academic composition and centered page numbers are retained. The local adapter keeps the existing QuantBench interfaces. No network imports are needed.

## Page and type

A4, 28 mm side margins, 25 mm top and 30 mm bottom; 154 mm text width. Use automatic pagination, not a fixed page count. Use Russian hyphenation and optimized line breaks. Avoid orphan headings, stretched word spaces and sparse pages.

| Element | Font | Size |
| --- | --- | ---: |
| Title | Source Serif 4 Semibold | 21 pt |
| Subtitle | Source Serif 4 | 11.5 pt |
| Text | Source Serif 4 | 11.5 pt |
| Abstract | Source Serif 4 | 11 pt |
| Section | Source Serif 4 Semibold | 14 pt |
| Subsection | Source Serif 4 Semibold | 12 pt |
| Tables and references | Source Serif 4 | 10.5 pt |
| Captions | Source Serif 4 | 10 pt |
| Figure labels | Source Sans 3 | 10 pt |
| Code | Source Code Pro | 10 pt |
| Equations | STIX Two Math | body scale |

Use static official Adobe releases (Source Serif 4.005, Source Sans 3.052, Source Code Pro upright 2.042), and retain the original STIX Two Math. Store licenses and SHA-256 checksums with fonts. The downloaded release commits are `2823e993c53fca27c5c8749f529b56a5a7c77b6b` (Source Serif), `ed1808970eb3c7301c9a523bee26473ba0bb62fa` (Source Sans), and `d3f1a5962cde503f9409c21e58527611d4a19ef1` (Source Code Pro). No system font dependency. Target body baseline spacing 15–16 pt, paragraph separation 6 pt. Use 22/10 pt and 16/8 pt spacing around sections and subsections respectively. Verify actual spacing in PDF rather than equating it with Typst leading.

## Figures and tables

Preserve the three-panel scientific figure and its numerical data. Use a 154 mm canvas, legible Source Sans 3 labels, FP16 gray, INT8 blue, NF4 teal, distinct marker shapes and light/solid fills. Retain the zero reference for relative PPL, direct point labels and explicit units. Export SVG, PDF and PNG at the existing resolution.

Use booktabs-style tables, right-aligned tabular numerals and left-aligned captions. Retain equation numbering and all references. Use a nearly monochrome text palette.

## Evidence integrity and acceptance

Keep all scientific content, formulas, numerical values, references, raw evidence, measurement code and Python requirements unchanged. Reuse the existing build and check scripts. Verify rendered pages, glyph coverage, font embedding, margins, line lengths, spacing, clipping, collisions, captions and pagination. Rebuild byte-identical publication outputs in CI. Do not invent author metadata.
