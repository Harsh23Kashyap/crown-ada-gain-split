# UI spec: where CROWN-Ada's gain comes from

Written before any site code. The page follows the package standard (website section) and the site starter for loading, Retry, storage, playback, export and the 404 page; everything below is this study's own design.

## Audience and job

Readers who know neural network verification: a professor or student skimming for one minute, and a reviewer who wants to check one image by hand. The page has one job: show what the paper set out to do and how CROWN bounds a network, then show that on our retrained network a little under half of CROWN-Ada's certified-radius gain over Fast-Lin survives when the adaptive slopes are used only in the last backward pass, and let the reader open any of the 95 cohort images to see that split for themselves.

## Direction

- Product: a study page that splits CROWN-Ada's certified-radius gain over Fast-Lin into its two passes, for verification researchers.
- Character: exact, sober, a little mechanical.
- World: a bound-propagation worksheet. Graphite pencil on pale green-grey paper, with one ink reserved for what CROWN-Ada certifies.
- Moment: the gap ruler, the one measured chart (below). Everything else stays quiet.
- Signature: the pass chip (below), used wherever a variant is named and nowhere else.

## Type pairing

- Galvji (system font on macOS) for headings, text and controls. Fallbacks: Avenir Next, Segoe UI, sans-serif.
- PT Mono (system font on macOS) for radii, shares, test indices and claim ids, with tabular figures. Fallbacks: Menlo, Consolas, monospace.
- No web font is downloaded, so nothing shifts on load and nothing needs a font license in the build.
- Weights 400 only, with hierarchy from size and colour. Sentence case everywhere, no tracked uppercase labels, no italic for emphasis.
- Scale (1.25 ratio, rem so it follows 200% and 250% text): 0.8125, 0.875, 1, 1.25, 1.5625, 2 and 2.5 rem. Body line height 1.55, headings 1.15. Text columns capped at 68ch.

## Palette with contrast

One neutral ramp tinted toward the paper, one accent. Measured ratios are in palette.json and checked by `python3 -m prt contrast`.

| Role | Light | Dark | Use |
|---|---|---|---|
| Page | #f6f7f5 | #141816 | background |
| Surface | #ffffff | #1c211f | case panel, disclosures |
| Text | #1c211f | #e6ebe8 | primary text |
| Secondary | #434b47 | #c3ccc7 | paragraphs under headings |
| Muted | #5a625e | #a3ada8 | meta, axis labels, hatch strokes |
| Ink | #1f6e57 | #5fc2a2 | links, focus ring, accent text, primary button |
| Accent | #33997a | #33997a | chart marks for CROWN-Ada and the selected case (non-text, 3:1 or better) |
| Rule | #7a837e | #6f7a75 | axis lines and chart frame (non-text, 3:1 or better) |

Hairline borders are the text colour at 10% opacity and carry no meaning, so they are not in the contrast list. No hue gradients, glows or coloured shadows.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 12, between groups 24 to 32, between sections 48. Page edge 24 on phones and 32 on wider screens. Controls are at least 44px tall.

## Layout archetype

Worksheet split. On the first screen the left column holds the question, what the paper showed, our finding with its denominator, the control result and one action; the right column holds the case panel with one saved case already loaded (the application view). Below the split, disclosures for the paper, the reproduction, the extension, the application, methods and limits, evidence, and sources and licenses. On tablets and phones the columns stack in reading order: question first, case panel second. At 64rem and wider the left column stays in view (sticky) while the case panel scrolls. The evidence is a table while the case panel is at least 34rem wide (in root text units, so 200% text switches earlier) and a stacked list below that, chosen by a container query. Label and value facts use `.pair-list` and card rows use `.stack-grid` so they stack at 200% and 250% text instead of squeezing.

## Signature visualisation: the gap ruler and the pass chip

The research object is a 2 by 2 design: each certified radius is computed with one rule for the hidden-layer bounds and one rule for the final backward pass, each rule being Fast-Lin's same-slope ReLU lower bound or CROWN-Ada's adaptive one.

- Pass chip: two small cells, hidden layers on the left and final pass on the right. A cell drawn with parallel hatch lines means Fast-Lin, whose lower bound is parallel to its upper bound; a solid ink cell means CROWN-Ada. The four variants are hatched/hatched, hatched/solid, solid/hatched and solid/solid. The chip is decoration next to a text label, hidden from screen readers.
- Gap ruler (the one measured chart): a 0 to 1 axis where 0 is an image's Fast-Lin radius and 1 its CROWN-Ada radius. Row one has 95 ticks, each image's share kept when only the final pass uses CROWN-Ada; row two has 95 ticks for the intermediate-only share. The cohort values from claims.json (0.4175 with its interval, and 0.5354) are marked on their rows. The selected case is drawn in the accent, the comparison case as an outlined tick. Each tick is a measured value from the validated per-image file; nothing is smoothed.
- MNIST pixels are not shown: the MNIST license statement has not been checked, so images are named by test index, label and target only.

## Control states

- Case select and compare select: native `select` elements with visible labels, 44px tall, ink focus ring. Changing either redraws the ruler and the evidence list and saves both choices (best effort; storage denied or corrupt falls back to the saved default case).
- Walkthrough: Play steps through the four variants once (finite, 4 steps, 1.2 s each), Pause stops it, Reset returns to step 1, and the step buttons jump directly. The state line reads "paused", "playing" or "done" in words. A hidden tab pauses it. Under reduced motion the Play control is hidden and all four steps are shown at once.
- Export: a button that downloads `crown-split-cases.json` with provenance; disabled never, because a case is always selected.
- Loading: the status line has `aria-busy="true"` and reads "Loading saved results". Errors: an explained message with a Retry button.
- The walkthrough highlight (a 10% accent surface step) appears only after Play or Reset is used, so the resting page has no unexplained selection.
- Hover is a colour step only, never movement.

## Motion

Only the walkthrough moves, and it moves nothing on its own: each step changes which variant is highlighted, with a 150 ms colour transition. No entrance animation, no looping motion, no scroll effects.

## Copy tone

Plain, specific, with denominators. Headings name their own setting (the paper's model, or our retrained network), so no claim about one condition sits under a heading about another. Numbers on the page come from claims.json; per-image values in the case panel come from the validated per-image file and say so. No exclamation marks, no hype words, no trailing periods on labels and buttons.

## References used and the decision each informed

1. unslop, signs.md and SKILL.md (Damir Sokolovsky, CC BY 4.0, commit 620163e): quiet chrome with one accent, sentence case, weights 400 to 500, one main chart with a single highlight colour, and the template check that led to the pass chip instead of generic cards.
2. The /ui skill's design-thinking and colour rules: a muted paper-and-graphite ramp instead of the default neon or purple palettes, the 1.25 type scale, and the rendered self-check at desktop and narrow widths.
3. The paper's ReLU relaxation (Theorem 3.2 and Corollary 3.3 of arXiv 1811.00866v1) and the adaptive lower bound in the released get_bounds_ours.py (lines 117 to 175, Apache-2.0): the hatch for Fast-Lin's parallel lower bound and the solid cell for the adaptive one.
4. The registered endpoint in PROTOCOL.md (S as a ratio of means between Fast-Lin and CROWN-Ada): the 0 to 1 gap axis, so every tick is read against the same two ends.
5. The site starter's base layout (stack-grid, pair-list, scroll regions, 44px controls): the stacking rules that keep the case panel readable at 250% text on a phone.
