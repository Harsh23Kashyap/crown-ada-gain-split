# Unslop review

Checklist: unslop by Damir Sokolovsky, SKILL.md and references/signs.md, CC BY 4.0, commit 620163e. Direction as written in UI-SPEC.md: exact, sober, a little mechanical; a bound-propagation worksheet with one ink for what CROWN-Ada certifies; the gap ruler is the one rich moment and the pass chip the signature.

## Screens looked at

Three screenshots from the second QA run (40 of 40 checks passed), opened as images: desktop-home.png (1440 by 2062), tablet-text-200.png (768 by 9749) and phone-text-250.png (390 by 19816). The cap for this stage is 3, so the screenshots of the later runs were not opened; the fixes below were checked by measurement instead (last section).

## Signs found and fixes

Each line: the sign, where it was, the fix.

1. Spacing and layout: the evidence table squeezed its variant column into 2 to 6 lines while the number columns held empty space (desktop), and at 200% text the comparison column ran off the panel (tablet). Fix: number columns shrink to fit, and below a 34rem case panel the table gives way to a stacked list (container query).
2. Type: automatic hyphenation broke labels and table cells mid-word ("fi-nal", "hid-den", "bound-s.jsonl"). Fix: hyphens off for the site; the file path is set in code type.
3. Type: the headline broke inside a method name ("CROWN-" at a line end). Fix: CROWN-Ada's and Fast-Lin do not wrap inside the headline.
4. Colour: three accent-coloured figures in one sentence of the finding, so no single number led. Fix: only 0.4175 keeps the ink colour; the interval limits are plain text colour in the figure face.
5. Details: at rest the last table row and the right axis label carried the walkthrough highlight, an unexplained selection. Fix: the highlight appears only after Play or Reset.
6. Details: the disclosure summaries had lost their open and closed marker (flex layout on summary). Fix: native marker restored, in the muted colour.
7. Copy: six headings in a row used the same "Label: description" hinge. Fix: plain headings that still name their setting, for example "Reproduction on our retrained network, compared with the paper's Table 6".
8. Layout: below the fold on desktop the left column was empty beside the long case panel. Fix: the left column stays in view (sticky) at 64rem and wider.
9. Layout at 250% text on a phone: edge padding in rem left a 228px measure inside the case panel, and the page grew to 19,816px, past the height at which a full-page capture repeats tiles. Fix: edge padding capped by the viewport, the finding no larger than body text on narrow screens, shorter chart labels and captions. Measured height afterwards: 15,875px.

Checked and not present: hue gradients, gradient text, glows, coloured shadows, blobs, emoji, sparkle badges, uppercase tracked labels, weights above 400, italic emphasis, exclamation marks, looping or bouncing motion, more than one accent, a second chart.

## Template check

With the product name swapped, the page would not fit another study: the pass chip encodes the 2 by 2 design of this extension (hidden-layer rule, final-pass rule), and the ruler's two ends are each image's own Fast-Lin and CROWN-Ada radii.

## Verification after the fixes

- Local probe with the QA runner's own overflow and narrow-text rules (qa/logs/probe.mjs): phone at 250% text 390px wide, page 15,875px tall, 0 overflowing elements, 0 squeezed texts, stacked evidence list shown; tablet at 200% text, 0 and 0; desktop at 100%, 0 and 0, table shown.
- The full QA runs after the fixes are in qa/qa-report.json and qa/history/.
- Not checked: the screenshots taken after the fixes were not opened (3-screenshot cap), and no spoken screen-reader session was run.

## Suggestions not applied

- A drawn ReLU relaxation (the chord and both lower lines over one interval) in the paper disclosure would explain the hatch better than words, but it would be a second figure; left out under the one-chart rule.
- MNIST digits beside each case would make the cases recognisable; left out until the MNIST license statement is checked.
