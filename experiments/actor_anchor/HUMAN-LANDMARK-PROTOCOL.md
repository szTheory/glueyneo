# Human landmark pilot: preregistered preparation

This is a task-usability pilot, not emulator acceptance or a test proving that
humans are better than models. One human pilot cannot establish agreement.
Do not inspect experiment roles, ordering, desired motion, prior results or answer
maps. No prior annotation or example answer will be shown before export.

The pilot contains ten shuffled images: four uniformly sampled existing captures,
five original code-generated toy controls and one hidden byte-identical repeat.
Selection must precede labels and must not favor motion or passing results.
The original capture files are copied unchanged. Display zoom and annotation
overlays do not alter evidence bytes. Toy controls are visibly synthetic and
cannot establish real-game specificity or a hardware/animation-invariant pivot.

For each image, confirm inspection and list every recognizable humanoid figure,
up to eight; record overflow if more. Zero figures is valid. Describe visible
appearance without guessing a player/enemy role. A figure is explicitly linked
to a player only when an unambiguous visible player marker identifies it;
otherwise controlled-player identity is unknown.

For each figure, annotate these three visible features using uncertainty boxes:

- Head center: plausible center of the visible head/helmet outline.
- Pelvis midline: visible waistband/pelvis midpoint where the legs join.
- Lowest visible sole: midpoint of the lowest visible shoe sole; separately mark
  airborne yes/no/unknown. A visible sole is not necessarily ground contact.

Choose visible, ambiguous, occluded or unknown independently per feature.
Visible means the feature is inspectable, not zero uncertainty. Ambiguous may have
an uncertainty box or remain unlocalized. Unknown/occluded must remain unlocalized
with a reason. Do not draw a hidden body point or substitute an entire-figure box.
Use unknown when the requested anatomy cannot be identified. Never force a point
to match apparent movement. These visible features may move with animation.

Use Add figure, enter its description, choose a feature and drag its uncertainty
box on the enlarged image. Zoom changes only display scale. Clear a box before
marking unknown/occluded. Review all ten images, then export local JSON. There are
no uploads, online services or automatic feedback. Keep the export private.

## Frozen analysis and controls

Report completion time/interaction problems, candidate coverage, unknown/occlusion,
identity uncertainty, rectangle areas and hidden-repeat consistency separately.
Do not score the human against the prior model answers or choose a displacement
threshold. A broad rectangle containing a toy target is not precise performance.

The five source-known toy controls are: a visible figure, the same source anchor
with a changed head/art offset, no figure, an occluded pelvis, and two similar
unmarked figures. Report visible-feature target containment and uncertainty width,
absence/identity-unknown/occlusion handling and source-specified toy-anchor versus
feature changes. Do not reinterpret toy anchor truth as real-game physics.
No automatic pass score is defined for the pilot.

Only after the pilot export is frozen may usability/coverage justify a separately
prepared full study with two independent HUMAN raters, separate shuffled packages,
no shared answers and independent output freezes. Measure disagreement and unknown
specificity rather than assuming superiority. Current captures lack independent
real-scene physical-position and animation-invariance truth; human agreement alone
does not supply it. No oracle adoption, criterion change or passing receipt follows.

Start labeling begins the active-session timer. Pause excludes breaks; unpaused idle time remains included. This measures session elapsed time, not human effort. Exported human status is self-reported, not proof of authorship.
