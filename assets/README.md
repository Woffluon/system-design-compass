# Visual assets

This directory holds the vector brand marks and archived cover illustrations for System Design Compass. All files in `assets/` stay outside the distributable `skills/system-design-compass/` runtime package so the package ships only Markdown, YAML, and stdlib Python scripts.

| File | Format | Dimensions / viewBox | Size | Role |
|---|---|---|---|---|
| [system-design-compass-logo.svg](system-design-compass-logo.svg) | SVG | `0 0 256 256` | `507` B | Primary square symbol (`Vector Gate`) for README headers, avatars, and favicons. |
| [system-design-compass-logo.png](system-design-compass-logo.png) | PNG | `512x512` | `22.3` KB | Transparent-background RGBA raster export of the primary square symbol. |
| [system-design-compass-lockup.svg](system-design-compass-lockup.svg) | SVG | `0 0 944 256` | `6.3` KB | Horizontal combination mark pairing the `Vector Gate` symbol with the outlined wordmark. |
| [system-design-compass-hero.png](system-design-compass-hero.png) | PNG | `1376x768` | `1.42` MB | Archived 2026-10-29 physical maquette editorial cover illustration. |
| [system-design-compass-hero-legacy.png](system-design-compass-hero-legacy.png) | PNG | `1774x887` (`2:1`) | `2.27` MB | Archived 2026-09-30 baseline cover illustration kept for provenance. |

## Vector Gate geometry

The `Vector Gate` mark replaces the earlier 72-tick dial illustration with two flat `<path>` elements (`3` subpaths, `11` drawing commands, `3` `Z` closures). It uses zero gradients, zero raster filters (`feGaussianBlur`, `feColorMatrix`), and zero `<text>` tags.

| Component | Coordinate specification (`256x256` grid) | Visual role |
|---|---|---|
| Invariant state ring | Centered at `(128, 128)`, outer radius `R_out = 100`, inner radius `R_in = 68`, thickness `32` units | Bounded state ownership and failure containment boundary. |
| Northeast decision gate | Open aperture in the 45-degree northeast quadrant with cut jaws angled at `150` degrees and `120` degrees, parallel to the needle edges across a `22`-unit negative-space channel | Single decision exit through system constraints. |
| Asymmetric compass needle | Northeast apex at `(230, 26)` (`2` units past the `28..228` ring bounding box), waist vertices at `(100.67, 100.67)` and `(155.33, 155.33)`, southwest tail at `(80.66, 175.34)` | Directional axis resolving trade-offs toward one verified route. |
| Invariant state core | Circular negative-space cutout centered at `(128, 128)` with radius `r = 15.5` (`fill-rule="evenodd"`) | Central invariant state owner anchoring the decision axis. |

## Color system

The shipped SVGs use two flat colors on a transparent canvas, with monochrome (`#0F172A`, `#2563EB`, `#000000`, or `#FFFFFF`) and dark-surface pairings specified below.

| Role | Name | HEX | RGB | Usage |
|---|---|---|---|---|
| Primary structural ink | Invariant Slate | `#0F172A` | `15, 23, 42` | Outer circular state boundary ring and wordmark paths on light backgrounds. |
| Directional accent | Verification Cobalt | `#2563EB` | `37, 99, 235` | 45-degree northeast compass needle in both the standalone symbol and lockup. |
| Light surface | Drafting Paper | `#F8FAFC` | `248, 250, 252` | Light container background for documentation and print sheets. |
| Dark surface | Deep Slate Canvas | `#090D16` | `9, 13, 22` | App icon tile and dark-mode container background (paired with `#F8FAFC` ring and `#3B82F6` needle). |

## Typography and scale rules

In [system-design-compass-lockup.svg](system-design-compass-lockup.svg), the two-line wordmark (`SYSTEM DESIGN` at `56` units cap height, `Y=54..110`, above `COMPASS` at `66` units cap height, `Y=134..200`) is derived from `Inter SemiBold`. All glyph contours are converted into self-contained `<path>` outlines using `M`, `L`, `Q`, `C`, `H`, and `V` path commands (`248` drawing commands and `22` `Z` closures in the wordmark `<path>`; `259` drawing commands and `25` `Z` closures across the full lockup) so rendering stays identical across machines without installed fonts.

| Parameter | Rule |
|---|---|
| Minimum symbol size | `16px` (`16x16` favicon and inline badge floor). |
| Minimum lockup size | `120px` width (`32px` height). Below `120px` width, use [system-design-compass-logo.svg](system-design-compass-logo.svg) alone. |
| Clear space | Leave at least `31` grid units (equal to the diameter of the `r = 15.5` central state core, or `12%` of symbol height) of empty margin around all four sides. |
| Prohibited modifications | Do not add drop shadows, blur filters, gradients, or dial ticks. Do not rotate the needle away from its 45-degree northeast axis. |

## Historical cover provenance

The archived raster covers [system-design-compass-hero.png](system-design-compass-hero.png) (`1376x768`, generated 2026-10-29) and [system-design-compass-hero-legacy.png](system-design-compass-hero-legacy.png) (`1774x887`, generated 2026-09-30) remain in this directory so earlier commits and external references continue to resolve.
