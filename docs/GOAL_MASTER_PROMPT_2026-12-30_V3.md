# CHARMORPH INDIAN CHARACTER MASTER PROMPT V3 (DETAILED CONTRACT AND FAILURE LEDGER)
# SUPERSEDED AS THE WORKING GOAL 2026-12-30: see docs/PLAN_2026-12-30_GNM_CHARMORPH_V1.md.
# This file stays as the reference atlas (facts, annotations, procedures, measurements).
# File: /home/riju279/Documents/code/CharMorph/docs/GOAL_MASTER_PROMPT_2026-12-30_V3.md
# Written 2026-12-30. Supersedes V2 (docs/GOAL_MASTER_PROMPT_2026-12-30_V2.md) and V1
# (docs/GOAL_MASTER_PROMPT_2026-12-30.md). If V1, V2 and V3 disagree, V3 wins.
# If this text and an actual reference image disagree, the image wins and the conflict is logged.

[V3-00] PURPOSE OF THIS FILE
[V3-00.1] This file is the executing agent's contract, index and memory for the CharMorph Indian
female character project. It exists because the previous version (V2) was too short, gave only
headlines, and let the agent repeat mistakes and burn passes. This file states, in detail:
  a) which reference image to open, when, which panel, which camera angle, what to look at;
  b) every fact read from the actual reference pages, with an ID, so it can be grepped;
  c) every verification procedure and threshold, step by step, with commands;
  d) every stage, sub-defect, code hook, and acceptance gate;
  e) a full failure and loop ledger from passes 1 to 22, with root cause and the guard that
     must stop it from ever happening again;
  f) checklists for every pass, every stage lock, every fresh session and every context loss.
[V3-00.2] The executing agent must not rely on its own memory of the references or on a summary.
It must open the absolute file paths listed here at the moment of judging.
[V3-00.3] Size and shape: this is a working document, not prose. Read it by grep IDs.

[V3-01] GREP AND INDEX SCHEME (READ THIS FIRST)
[V3-01.1] Every element has a unique bracketed ID at the start of its line or block:
  [V3-nn]        top level contract section n (this file's own structure)
  [IDX-nn]       lookup index rows: "if situation, grep this, read that"
  [REF-Pnnn]     a reference page entry (pg-038, pg-039, pg-041, wet pages)
  [REF-CROP-nn]  a supporting crop file entry
  [ANN-nn]       an owner annotated screenshot entry (Desktop files)
  [H-nn]         hair fact from the actual reference pages
  [F-nn]         face and skin fact from the actual reference pages
  [B-nn]         body and figure fact from the actual reference pages
  [C-nn]         clothing fact from the actual reference pages
  [A-nn]         accessory fact from the actual reference pages
  [G-nn]         gate definition (numeric or visual)
  [PROC-nn]      procedure (camera match, montage build, tone sample, silhouette, landmark, bun)
  [STAGE-n]      stage contract block
  [D-nn]         defect entry for a stage (what is wrong, reference fact, code hook, fix, gate)
  [L-nn]         failure and loop ledger entry (symptom, root cause, fix, permanent guard)
  [PASS-nn]      recorded pass from the history (what changed, numbers, result)
  [CODE-nn]      code and function reference entry
  [CMD-nn]       exact command block
  [CHK-nn]       checklist entry
  [FUT-nn]       future stage work item (later stages so nothing is forgotten)
[V3-01.2] Grep examples that must work (case sensitive tags are all upper case):
  grep -n "FACT" file          -> all facts
  grep -n "\[H-" file          -> hair facts
  grep -n "\[F-" file          -> face facts
  grep -n "\[ANN-" file        -> annotated screenshot entries
  grep -n "\[L-" file          -> failure ledger
  grep -n "\[G-" file          -> gates
  grep -n "\[STAGE-2" file     -> stage 2 contract
  grep -n "\[D-1" file         -> stage 1 defects
  grep -n "\[PASS-" file       -> pass history
  grep -n "\[PROC-" file       -> procedures
  grep -n "\[CMD-" file        -> commands
[V3-01.3] Order of authority, highest first:
  1. the owner's live words in chat (mid-turn correction wins immediately);
  2. the actual reference image files at absolute paths;
  3. the owner's annotated screenshots on ~/Desktop (re-list every pass; new ones outrank old);
  4. this file (V3);
  5. V2, V1 (historical only);
  6. the agent's memory, its summaries, and any previous chat text (lowest; never evidence).
[V3-01.4] When two references conflict (for example pg-038 says no long face-framing lock while
pg-041 shows a thin tendril), apply [H-05] ruling: thick lock forbidden everywhere, at most one
thin wisp per side; note the conflict in the report; ask the owner only if the ruling cannot
explain what he marked.

[V3-02] LOOKUP INDEX: SITUATION TO ACTION (IDX TABLE)
[IDX-01] Situation: fresh session or context loss after compaction.
  Grep: "[V3-06]" and "[CHK-FRESH]" and "[L-22]" and "[L-23]".
  Read: sections V3-06, V3-07, CHK-FRESH checklist, then open reference pages listed in V3-03.
  Never act before that.
[IDX-02] Situation: about to change hair guides, copies, material or render lighting.
  Grep: "[H-" "[L-1" "[STAGE-1" "[D-1" "[CODE-HAIR".
  Read: all H facts, stage 1 block, defect D-11 to D-19, code entries for make_hair_clumps and
  make_hair_copies, ledger L-01 to L-09.
[IDX-03] Situation: about to judge a hair render.
  Grep: "[G-MONTAGE" "[PROC-CAMERA" "[PROC-MONTAGE" "[H-01" "[H-04" "[ANN-".
  Read: procedure entries PROC-01 to PROC-03, gates G-01, G-02, G-03, open the reference page and
  the annotation images, then build the montage. A bare render is never evidence.
[IDX-04] Situation: about to touch the face, eyes, brows, skin or tone.
  Grep: "[F-" "[STAGE-2" "[D-2" "[G-TONE" "[G-FACE".
  Read: all F facts, stage 2 block, defects D-21 to D-29, procedure PROC-05 (tone), PROC-06
  (landmark), and failure entries L-10 to L-14.
[IDX-05] Situation: about to judge a face render.
  Grep: "[CHK-FULLLOOK" "[PROC-CAMERA" "[F-01" "[F-02".
  Rule: full look only (skin, brows, dark brown iris applied). A bare head is never evidence.
[IDX-06] Situation: about to change the body or answer anything about body proportions.
  Grep: "[B-" "[STAGE-3" "[FUT-3" "[L-19".
  Rule: body stays untouched while hair or face is open.
[IDX-07] Situation: about to start clothing work (sari, blouse, border, pallu) or accessories.
  Grep: "[C-" "[A-" "[STAGE-4" "[FUT-4".
  Read: dry page facts only; the wet sari page pg-040 is forbidden as a target.
[IDX-08] Situation: something "looks wrong" but you cannot name it.
  Grep: "[PASS-22]" and "[L-20]" and "[L-21]".
  Rule: stop, open the reference page, build a matched-camera montage, name the difference in
  reference terms; do not tune numbers until the difference is named.
[IDX-09] Situation: a number passes (coverage, penetration, RMS, IoU) but the render still looks
wrong to a vision read, or the reverse.
  Grep: "[L-12]" "[L-13]" "[G-VISION".
  Rule: both must pass; a numeric pass with a vision fail is a fail; a vision claim cannot override
  a numeric gate that fails; diagnose which gate encodes the wrong thing (see PROC-09).
[IDX-10] Situation: bridge not answering, stale code, wrong scene state.
  Grep: "[CMD-BRIDGE" "[L-16]" "[CODE-ENV".
[IDX-11] Situation: asked to show the owner something in Blender.
  Grep: "[CMD-SHOW" "[CHK-SHOW".
  Rule: only when he asks; open in his Blender GUI; never headless-edit a .blend his window holds.
[IDX-12] Situation: about to write a new script or new function.
  Grep: "[L-18]" "[V3-14]".
  Rule: extend agent_api.py with a documented parameter, or reuse run_copies.py; one-off scripts
  are forbidden when the driver fits.
[IDX-13] Situation: about to report to the owner.
  Grep: "[V3-05]" "[CHK-REPORT".
  Rule: follow the exact report template; attach montages with MEDIA; numbers from tool output.
[IDX-14] Situation: tempted to say a stage is locked.
  Grep: "[G-STAGELOCK" "[CHK-LOCK".
  Rule: lock only when montage, vision, numbers, and the owner having seen it all pass.
[IDX-15] Situation: an annotation on Desktop was never explained.
  Grep: "[ANN-" "[H-06" "[H-07" "[H-08" "[F-07" "[F-08".
  Rule: every cyan mark must be either solved or explicitly listed as still failing.
[IDX-16] Situation: about to judge the top of the hair from the top view.
  Grep: "[H-15]" "[G-TOP]".
  Rule: the reference has no top view; the top passes by the one-part smooth-crown rule plus
  the absence of channels and troughs; never claim "the reference shows the top".

[V3-03] MASTER REFERENCE ATLAS (ABSOLUTE PATHS, WHAT EACH FILE IS FOR)
[REF-P038] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-038.png
  Page: 1344x756 PNG, four-view full-body turnaround of the dry woman.
  Panels left to right: front (facing viewer), left profile (facing image-left), right profile
  (facing image-right), back (facing away). No top view, no closeup, no labels, no captions.
  Look at it for: hair silhouette and bun size in profiles and back, temple/sideburn cleanliness,
  nape wisps, crown profile line (no added height), nose profile line (both profiles), body
  proportions front/profile/back, sari drape and pallu on the LEFT shoulder, blouse neckline
  front and deep scoop back, bangle on the LEFT wrist, earrings, barefoot, skin tone on arms,
  midriff and feet; overall posture (upright, arms at sides, relaxed).
  Never use it for: a top view (does not exist), a face closeup (too far), a true 90 degree
  camera measured with a protractor (panels are studio profile, judge shape not pixels first).
  Exposure and colour: neutral gray studio, soft even frontal/overhead light, faint floor
  shadows, natural satin skin highlights especially forehead/shoulders/upper chest and arms.
  A small pale four-point star artifact sits over the lower sari in the back view; ignore it.
[REF-P039] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-039.png
  Page: 1344x756 PNG, six face closeups in a 3 columns x 2 rows grid, each cell about 435x361
  (V1 measurement: panel 1 top-left starts around +14+18). All frontal or near-frontal with
  downcast head tilt; the top-right and bottom-right are head-lowered three-quarter-ish; none
  is a 90 degree lateral profile.
  Subject: young South Asian woman, warm medium-brown skin, dark brown eyes, natural dark brows,
  small round maroon/dark-red bindi centred between the brows, silver jhumka-style dangling
  earrings both ears, maroon blouse and dark blue/purple drape on one shoulder, neutral to soft
  downcast expression, dry matte skin with soft T-zone sheen.
  Look at it for: hairline shape (rounded, high, softly irregular baby hairs, NO straight edge,
  NO widow's peak, NO fringe), centre part (one narrow pale line at the front hairline that
  continues back over the upper scalp as a narrow pale line), crown surface (smooth, flat,
  glossy, combed back, close to skull, no puff, only the single narrow part gap, no large
  thinning patches), temple and sideburn (hair pulled back around the ears, ears and earrings
  exposed, no thick or long sideburn, only sparse short fine baby hairs in front of the ear),
  tendril (thin wispy curved strands: single fine strands or small groups, a longer S-curve at
  the cheek on one side, shorter curls near ear/cheek/jaw on the other; NOT thick ringlets),
  eyebrows (natural dark, softly arched, moderate thickness, NOT thick black pasted slabs,
  NOT sparse), eyes (dark brown almond, slightly deep-set, soft upper-lid fold, normal opening,
  no staring white sclera, no pale grey/green iris), nose from front and three-quarter
  (medium width, softly straight bridge, rounded soft tip, moderate projection, moderately
  defined alae, not flared), lips (medium-full, slightly fuller lower lip, soft bow, closed
  neutral, natural rose-brown), face shape (soft oval/round, cheeks full and softly rounded,
  medium-high smooth forehead, small rounded chin modest projection, soft jaw never angular,
  slender neck), skin texture (visible fine pores around inner cheeks and nose, mild uneven
  pigmentation, subtle redness around cheeks and nose, soft darker under-eye, a few faint
  small marks/blemishes, fine forehead expression lines in some panels; matte-dry finish
  with soft natural T-zone sheen; no droplets, no heavy gloss).
  Look at it for accessories too: small round maroon bindi, silver jhumka earrings.
  Never use it for: a true nose profile (no lateral panel), the back of the head, the bun,
  the nape, the top-down crown.
[REF-P041] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-041.png
  Page: 1344x756 PNG, four-view full-body turnaround of the dry woman, same layout as pg-038:
  front, left profile, right profile, back. No top view.
  Look at it for: the sharpest hair statements of the dry sheets: hair drawn tightly and smoothly
  over the crown and temporal areas, close rounded skull silhouette without added height; temple
  neat and swept back, not a long sideburn; a thin loose curved tendril escapes in front of the
  ear on EACH side and falls along the cheek toward the jaw, a delicate wisp, not a curtain;
  ear exposed with earring visible; main mass passes above and behind the ear; back hair gathered
  smoothly toward the lower back of head, no visible parting from the back; nape hairline tidy
  with a few short curly flyaway strands around the neck and below the bun; bun low, compact,
  rounded to slightly ovoid chignon, centred at lower occiput / upper nape, below ear-top level,
  just above the neck, projecting modestly in profile, modest size, controlled coils with a few
  loose loops and short wisps (not lacquered, not high, not large, not on a stem); front view:
  very dark brown/black hair, narrow centre or barely off-centre pale part line at the front
  hairline, forehead fully exposed, no fringe, clean rounded hairline, smoothing back on both
  sides, only very fine short wisps near temples/cheeks; nose in both profiles: medium length,
  generally straight bridge with at most a very slight dorsal convexity, moderate projection,
  softly rounded slightly down/neutral tip, soft nostril and alar contour; skin: warm medium
  brown/tan, even tone with olive-golden undertone, smooth, natural dewy satin highlights on
  forehead, shoulders, upper chest/back and arms; clothing: dark navy/indigo sari with broad
  rust-maroon and antique-gold border, pallu over the LEFT shoulder hanging down the back,
  fitted maroon short/elbow-sleeve blouse with rounded scoop front and much lower open back
  leaving a band of back/waist skin, slim gold bangle at LEFT wrist, bare feet; dry fabric soft
  sheen, not soaked. Small pale four-point star mark on the lower sari back view; ignore.
  Note the conflict with pg-038 on the tendril (pg-038 says no long face-framing lock).
  Ruling: see [H-05].
[REF-P040-WET] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-040.png
  Wet sari version, droplets and sheen. FORBIDDEN as a target for skin, face, hair finish or
  clothing. Historical use only: the V1 hair flow read was taken from its profile (rp_big.png)
  which is one reason V1 facts drifted (bun called medium-large, tendril stated confidently).
  Never quote pg-040 as the reference for anything in stages 1 to 5.
[REF-P042-WET] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-042.png
  Wet woman in soaked top. Forbidden target. Later separate study if the owner asks.
[REF-P043-WET] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-043.png
  Wet man. Forbidden target.
[REF-P044-WET] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-044.png
[REF-P045-WET] /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-045.png
  Rain umbrellas. Forbidden target.
[REF-PDF] /home/riju279/Downloads/concept.pdf
  Source PDF. Extracted pages 000 to 045 at /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/.
  Extracted text at /home/riju279/.hermes/cache/scratch/gnm-research/pdf/concept.txt.
  Re-extract with pdftoppm if a page is ever questioned; never edit extracted pages in place.
[REF-CROP-01] /home/riju279/Documents/code/CharMorph/docs/locks/PROFILE_LOCK_2026-12-30.png
  Old profile lock panel (reference crop left, old CharMorph right). Historical only. It was
  built from the wet page crop. New montages replace it; keep the file, do not use as gate.
[REF-CROP-02] /home/riju279/.hermes/cache/scratch/ref_p40_profile.png
  Profile crop from pg-040 used for hair flow study. Flow direction study only; NOT a skin,
  finish, bun-size or colour target.
[REF-CROP-03] /home/riju279/.hermes/cache/scratch/ref_p40_profile_head.png
  Head crop of the same pg-040 profile. Same limits.
[REF-CROP-04] /home/riju279/.hermes/cache/scratch/rp_big.png
  3x enlarged pg-040 profile. Same limits.
[REF-CROP-05] New crops to build (procedure PROC-02): all comparison crops go under
  /home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/compare/refcrops/ and every crop
  records its source page path and crop geometry in a sidecar text file. Never judge with an
  uncropped full page if a panel is the target; never hide the page path in a filename only.

[V3-04] OWNER ANNOTATED SCREENSHOTS (DESKTOP) AND MARKS
[ANN-01] /home/riju279/Desktop/charmorph_hair_pass22.png
  View: Blender GUI right-orthographic profile of the saved pass 22 scene.
  Cyan mark A: dense jagged scribble over the crown/top hair: the crown is clumped with jagged
    upright tips.
    Maps to: [H-03], [H-04], [D-11], [D-12].
  Cyan mark B: outline in front of the ear running from upper temple down the cheek, with a
    small loop on the cheek in front of the sideburn curl and a line continuing up to the
    temple/hair boundary: thick dark sideburn/temple lock and second heavy lock; bare cheek
    strip flagged between them.
    Maps to: [H-05], [H-06], [D-13].
[ANN-02] /home/riju279/Desktop/charmorph_hair_pass.png
  View: Blender GUI top perspective of the same scene.
  Seven cyan loops over the hair, left to right: (1) tall wavy loop around a narrow light trough
    on the left; (2) jagged serrated loop around a second narrow gap; (3) small slanted oval
    upper centre over a lighter strand-filled patch; (4) slim vertical loop lower centre near
    the part; (5) larger vertical oval lower right of centre around a pronounced light area;
    (6) very thin long vertical spindle following a long narrow parting on the right;
    (7) short jagged multi-lobed blob near the right side.
    Meaning: multiple long light troughs / partings / gaps between locks visible from the top;
    the crown is not one continuous mass.
    Maps to: [H-02], [H-03], [H-15], [D-11].
  One isolated small oval in empty grid right of the head: stray mark, no geometry under it;
    do not treat as a defect.
[ANN-03] /home/riju279/Desktop/charmorph_hair_pass2.png
  View: Blender GUI side/rear three-quarter closeup, EEVEE (head turned, hair mass to the right).
  Cyan marks: (1) large anterior loop on the temple/cheek skin in front of the ear from near
    upper hairline down the cheek: skin strip where a thick hanging lock is wrong; (2) dense
    jagged scribble over the top hair above and behind the ear: clumped crown; (3) tall
    postauricular loop immediately behind the ear around skin and fine wisps at the mastoid:
    bare skin where hair should be tucked and covered; (4) small middle loop over loose hair
    at the upper nape; (5) lower nape loop near the loose hair on the neck: patchy sparse wisps.
    Maps to: [H-05], [H-06], [H-07], [H-08], [D-13], [D-14].
[ANN-04] /home/riju279/Desktop/charmorph_hair_pass20.png
  View: Blender GUI extreme profile closeup, Cycles GPU viewport at partial samples.
  Cyan marks: (1) large irregular loop around the nose and bridge: nose too bulbous, heavy
    rounded tip, too much projection; (2) tall cheek/temple loop beside the dark hanging
    sideburn lock: the slab; (3) small circle on the cheek right of the sideburn tip: cheek skin
    flagged; (4) far-right elongated loop near the rear cheek/temple edge: coarse pebbled skin
    bump and red blotchy tone.
    Maps to: [F-07], [F-08], [F-09], [F-10], [D-21], [D-25], [D-26].
[ANN-05] BEFORE EVERY PASS re-list Desktop:
  ls -lat --time-style=+%Y-%m-%d_%H:%M ~/Desktop | head -40
  Any new image newer than the last pass is a new owner annotation; open it with vision, list
  every mark, add an ANN entry here (append, never overwrite), map each mark to facts and
  defects, and address them in the pass. Do not ask the owner to re-explain marks that can be
  read from the image; do ask if a mark is ambiguous after comparing with the pages.

[V3-05] REPORTING CONTRACT (EVERY REPLY)
[V3-05.1] Language English only. Short lines. One item per line. Numbered. No wide tables.
No em dashes. No decorative quotes. Montages and renders attached with MEDIA:/absolute/path.
[V3-05.2] Required blocks in order for every pass report:
  BLOCK 1 PASS ID and defect: "Pass N. Defect: D-xx name. Reference: [H-xx] pg-0xx."
  BLOCK 2 Change: one structural change, exact parameters and code function.
  BLOCK 3 Numbers: curve counts per layer, total, guide count, resolution, sample count,
    camera yaw/pitch/lens, control values, probe numbers, gate numbers.
  BLOCK 4 Montages: absolute paths; for each: view, reference crop used, vision verdict sentence.
  BLOCK 5 Still failing: explicit list; never empty unless the stage lock gate [G-STAGELOCK] is
    actually met.
  BLOCK 6 Next: one defect, one structural change planned.
[V3-05.3] Forbidden in a report: "looks good", "reads as", "improved" without the montage and
the numbers; claiming a fix that only a front view verified; claiming "matches reference" when
the comparison was against this text.
[V3-05.4] If the owner interrupts with a correction: STOP the planned pass, apply the correction
first, restate the defect in his terms, then continue. Never infer permission from a question.
[V3-05.5] If a tool or install blocks the real path: say plainly what failed, try one alternative,
and if still blocked state the wall and the next human decision. Never fabricate numbers or
renders. Never say "done" for a stage without [CHK-LOCK].

[V3-06] FIRST ACTIONS IN A FRESH SESSION OR AFTER CONTEXT LOSS
[V3-06.1] Step 1: read this file by grep index, not by skimming: run
  grep -n "^\[V3-\|^\[IDX-" docs/GOAL_MASTER_PROMPT_2026-12-30_V3.md
  then read sections V3-00 to V3-09 fully before any edit.
[V3-06.2] Step 2: open the actual pages pg-038, pg-039, pg-041 with vision and re-read the
fact register in V3-08 against them. If a fact disagrees with the page, the page wins; append
a correction line to V3-08 and note it in the report.
[V3-06.3] Step 3: list ~/Desktop for annotated screenshots newer than your last pass; open each
and list its marks (ANN entries).
[V3-06.4] Step 4: check repo and bridge: git -C ~/Documents/code/CharMorph log --oneline -8;
git -C ~/Documents/code/CharMorph status --short; check bridge_ready2.json and the bpy process.
If agent_api.py changed since the last bridge start, copy it to the sandbox and restart the
bridge (CMD-BRIDGE). Never run two bpy sessions on the same scene.
[V3-06.5] Step 5: run the bare-head isolation test once (hide hair objects, render the head,
vision read): confirm skin clean and lighting unchanged. Then show hair again.
[V3-06.6] Step 6: build (or reuse) the comparison pipeline of PROC-01 to PROC-08 on the current
state before changing anything: one profile montage against pg-041 profile crop and one front
montage against pg-039 panel 1. This is now the baseline; record its numbers as PASS-BASELINE.
[V3-06.7] Step 7: start the next defect in stage order per [STAGE-1] or the first open stage.

[V3-07] WHY THIS FILE EXISTS: THE LOOP AUTOPSY SUMMARY (READ ONCE, THEN USE LEDGER)
[V3-07.1] Passes 1 to 22 of the hair stage did produce a working system (guide comb, sub-clump
ropes, layered copies, PBR hair, low bun), but they burned time on repeat cycles. Recurring
patterns, each with a ledger entry later:
  a) tuning numbers on the same structure (lift, wave, spread, k) without changing the cause;
  b) judging from render angles that did not match the reference view;
  c) declaring success from a front render while the top view still had channels;
  d) reading a written summary (V1) as if it were the reference page;
  e) naming the cause of a defect wrongly (temple roots blamed for shelves; bridge/low-band
     ear-height roots were the real cause);
  f) fixing one defect and reopening another (closing centre gap reopened apex, changing fuzz
     az range caused lateral puffs, pulling one side fixed the silhouette and broke coverage);
  g) using a numeric proxy as the goal (landmark RMS, coverage count) while the render failed;
  h) rebuilding whole hair layers (2-4 min renders plus bridge restarts) for changes that a
     parameter in run_copies.py could test first; and the reverse, changing parameters when
     the structure was the issue;
  i) 200k point penetration probes finding 0.1 percent while the visible seam was elsewhere;
  j) trusting a normal-sign clamp and probe that both inverted on a flipped normal patch;
  k) forgetting the side and back cameras while judging "hairline" on a profile only;
  l) assuming the open top view is not part of judging because no render was requested from it.
[V3-07.2] The ledger [L-01] to [L-22] in section V3-12 states each failure with the guard.
[V3-08] REFERENCE FACT REGISTER (READ DIRECTLY FROM PG-038, PG-039, PG-041)
[V3-08.1] Every fact below was read from the actual pages on 2026-12-30. When judging a render,
quote the fact ID in the report. If a page shows something different at higher zoom, open the
crop, look again, and correct the fact here with a dated line.
[V3-08.2] Source shorthand: P38 = /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/pg-038.png,
P39 = .../pg-039.png, P41 = .../pg-041.png. All dry targets.

[V3-08.3] HAIR FACTS
[H-01] Part, front hairline (P38 front, P41 front, P39 all panels).
  Fact: a narrow centre or barely off-centre pale part line at the front hairline; P39 says the
  part is central at the hairline and continues back over the upper scalp as a narrow pale line.
  Check: render the front view (matched camera, PROC-01) and the top view. The part must be one
  line, narrow, near centre, in the same place; it must not widen into a cleft over the crown
  and must not become a second channel.
  Gate: [G-TOP], vision check on the front montage.
[H-02] No second part, no channels (P39 top scalp; inference from P38/P41 profiles).
  Fact: the sheets show one hair surface without troughs. The owner's top-view annotation
  [ANN-02] shows our render violating this: seven marked troughs.
  Check: top perspective render at a matched head height; count visible troughs that expose
  lighter scalp or lighter under-layer along the flow. Target count: 1 (the part line itself
  only), and it must be shallow and narrow.
  Gate: [G-TOP], [G-COVERAGE], vision on the top render.
[H-03] Crown surface (P39 all panels, P38 profiles, P41 profiles).
  Fact: smooth, flat, glossy, combed back, close to the skull; rounded skull silhouette with no
  added height and no bouffant; only gap is the narrow part; no large thinning gaps.
  Check: matched profile montage vs P41/P38 profile; matched front montage vs P39 panel 1;
  measure the crown lift: silhouette of our scalp+hair vs reference at the vertex in pixels at
  the same head height. Target: silhouette IoU >= 0.92 [G-SIL]; no isolated upright clumps
  (vision).
[H-04] Crown outline, no spikes (owner marks [ANN-01] A, [ANN-03] 2).
  Fact: the reference silhouette at the top is a smooth rounded curve with at most very fine
  flyaways; no upright jagged tufts.
  Check: profile and front renders; look at the top outline at 1:1 pixel scale; count tufts
  taller than 2 percent of head height that break the curve.
  Gate: vision must state "silhouette smooth, flyaways only".
[H-05] Tendril ruling (conflict P38 vs P41 vs P39).
  Fact: P38 text read: no long deliberate face-framing lock. P41 profiles: a thin loose curved
  tendril in front of the ear EACH side falling along the cheek toward the jaw, a delicate
  wisp, not a curtain. P39: thin wispy strands, single fine strands or small groups, longer
  S-curve on one cheek, shorter curls near ear/cheek/jaw.
  Ruling: thick sideburn or heavy lock FORBIDDEN in every view. At most one thin fine wisp per
  side. A wisp is a single fine group, thin at root and tip, S-curved, ending at lower cheek
  or jaw, not covering the ear, not a slab, not doubled by a second heavy lock. Default: one
  wisp on each side, subtle; when the owner says "no tendril", remove both.
  Check: front and profile montages; width of the wisp group at the cheek relative to
  inter-pupillary distance: target <= 0.06 IPD; count of heavy locks: 0.
[H-06] Temple and sideburn (P38 front/profile, P41 front/profile, P39).
  Fact: hair drawn smoothly back over the temple; clean rounded temple hairline; sparse short
  fine baby hairs only in front of the ear; no thick or long sideburn; ear fully exposed with
  earring visible; hair passes above and behind the ear, tucked behind it.
  Check: profile montage at ear level; the region in front of the ear must be skin with at most
  short fine hairs; ear outline unobstructed.
[H-07] Behind ear and mastoid (P41 profile/back, P38 back; owner mark [ANN-03] 3).
  Fact: hair tucked and swept back behind the ear, covered; no bare skin at the mastoid.
  Check: three-quarter and profile renders; any visible skin patch behind the ear above the
  nape line is a fail; coverage probe must show 0 holes above hairline; vision on the
  three-quarter montage must agree.
[H-08] Nape (P38 back, P41 back; owner marks [ANN-03] 4 and 5).
  Fact: tidy nape hairline; a few short curly/fine flyaway strands beneath and around the bun,
  a soft hairline; not clumped sparse wisps on bare neck.
  Check: back and three-quarter renders; the nape line must be a clean soft edge of hair with
  short wisps; visual count of longer clumpy loops on the neck: reference allows a few short
  strands; a cluster is a fail.
[H-09] Bun position (P38 back/profile, P41 back/profile).
  Fact: low at lower occiput / upper nape, centred, below ear-top level, just above the neck.
  Check: profile render: bun horizontal centre line vs ear top and ear lobe lines; back render:
  bun centred on the head midline.
[H-10] Bun size (P38, P41).
  Fact: compact, small-to-medium, rounded to slightly ovoid chignon; modest; projects modestly
  behind the skull in profile. V1 wrongly said medium-large; V2 fixed.
  Check: measure bun width / head width at the back view and bun depth / head depth in profile
  from the reference crops; target ratio within 10 percent [G-BUN].
[H-11] Bun structure (P38, P41).
  Fact: softly coiled, controlled coils with a few loose loops and short wisps around the
  lower edge; not a lacquered ball; not high; not on a thin stem.
  Check: back and profile vision: coiled mass with subtle swirl and a few flyaways; solid, no
  through-holes reading as a hollow ring.
[H-12] Sides (P38 profiles, P41 profiles, P39).
  Fact: hair over the temporal and above-ear region lies close to the scalp, flat; only very
  fine flyaways break it.
  Check: front and profile; measure the gap between the scalp silhouette and the hair
  silhouette above the ear; target <= about 8 mm at head scale (compare reference crop); vision
  must not see a shelf.
[H-13] Hair colour and finish (P39, P38, P41).
  Fact: very dark brown/black; dry, matte-natural with a soft sheen; not wet, not lacquered,
  no grey/charcoal, no golden highlight.
  Check: vision on the profile montage under locked lighting; locked PBR only (CODE-MAT-HAIR).
[H-14] Hairline shape (P39, P38, P41).
  Fact: rounded, high on the forehead, softly irregular baby hairs, forehead fully exposed, no
  fringe, no straight edge, no heavy widow's peak.
  Check: front montage against P39 panel 1; trace hairline height at midline and at two
  temple points; vision.
[H-15] No top view exists (P38, P39, P41).
  Fact: none of the three dry sheets has a top-down view. The top of the head can only be
  judged by the one-part smooth-crown rule (H-01, H-02, H-03) plus absence of channels.
  Check: still render the top view (owner annotated it) and judge channels against [H-02];
  never write "the reference top view shows".

[V3-08.4] FACE AND SKIN FACTS
[F-01] Age and ethnicity read: young South Asian woman, Bengali per owner; soft, natural,
  minimal-retouch face (P39).
[F-02] Face shape (P39, P38, P41): soft oval/round; cheeks full and softly rounded; forehead
  medium-high, smooth, gently rounded; chin small, rounded, modest projection; jawline soft,
  never angular; neck slender.
  Check: front montage vs P39 panel 1; profile montage vs P38/P41 profile; measure chin
  projection relative to lips and nose in profile; jaw angle must read soft.
[F-03] Brows: natural, dark, softly arched, moderate thickness; hair-like, not painted slabs,
  not sparse; inner ends soft, arch peak about two-thirds out. Check: full-look front montage
  vs P39 panel 1; vision must not say "pasted", "slab", "bushy block", "sparse".
[F-04] Eyes: dark brown almond, slightly deep-set, soft upper-lid fold, normal upper-lid
  opening, no staring white sclera. Iris colour must read dark brown. Current render with pale
  grey-green/hazel iris is wrong. Check: full-look front montage; vision on iris colour and lid
  coverage.
[F-05] Lips: medium-full, slightly fuller lower lip, soft bow, closed neutral mouth, natural
  rose-brown colour; not thin, not pursed. Check: front and three-quarter montage.
[F-06] Chin and jaw relationship: small rounded chin, modest projection, soft jaw; neck
  slender; profile line from lower lip to chin to neck smooth.
[F-07] Nose front and three-quarter (P39): medium width bridge, softly straight, rounded soft
  tip, moderate projection, moderately defined alae, nostrils not flared; proportionate.
[F-08] Nose profile (P38 and P41 profiles): medium length; bridge generally straight with at
  most a very slight dorsal convexity; no prominent hump; moderate projection; softly rounded,
  neutral to slightly down tip; soft nostril/alar contour; both profiles consistent. NOT
  bulbous, NOT heavy, NOT strongly projecting, NOT upturned, NOT Greek high-straight, NOT wide
  flat. Current pass 20 render is bulbous and heavy: wrong ([ANN-04] 1).
  Check: matched profile montage; trace the dorsal line from root to tip and compare curvature
  and tip projection; numeric: landmark RMS [G-FACE], silhouette [G-SIL].
[F-09] Skin tone (P39, P41): warm medium-brown to medium-deep brown with golden-olive
  undertone; even across face, neck, arms, feet; natural satin/dewy highlights on forehead,
  shoulders, upper chest/back; no orange cast, no grey cast, no strong redness patch.
  Check: PROC-05 Lab sample: cheek patch and neck patch on P39 panel 1 and on P41 arm; compare
  with our render under locked lighting at matched camera. Gates [G-TONE], [G-TONE-NECK].
[F-10] Skin texture (P39): visible fine pores around inner cheeks and nose, finer on forehead;
  mild uneven pigmentation; subtle redness around cheeks and nose; soft darker under-eye; a
  few small faint blemishes; fine forehead expression lines in some panels; matte-dry finish
  with natural soft T-zone sheen; no wet, no heavy gloss. Current render has coarse pebbled
  bump and strong red-orange blotches: wrong ([ANN-04] 4).
  Check: 100 percent crop of cheek and nose region beside P39 crop at same pixel scale (crop
  comparison montage); vision must see fine pores, not coarse pebbles.
[F-11] Bindi: small round maroon/dark-red bindi centred between the brows (P39, all panels).
[F-12] Earrings: small silver dangling jhumka-style earrings in both ears (P39, P38, P41).
[F-13] No other face jewellery: no nose ring, no necklace visible on the dry pages.
[F-14] Eyebrow and eye colour harmony: brows dark near-black-brown; iris dark brown.
[F-15] Neck: slender, smooth, same skin family as face; no dark seam behind ear or down the
  neck from hair geometry; the seam seen in earlier passes was hair curves penetrating, not
  skin paint (ledger L-09).

[V3-08.5] BODY AND FIGURE FACTS
[B-01] Adult woman, upright relaxed standing, arms at sides, barefoot (P38, P41).
[B-02] Posture and proportions: normal adult female proportions; head small relative to body
  (about 7 to 7.5 heads); shoulders moderate and level; waist defined; hips moderate; legs
  adult length; compare silhouette at all four views (matched camera) [G-SIL].
[B-03] Skin on body: warm medium brown with golden-olive undertone, same family as face; arms,
  midriff and feet included; natural satin highlights; no mottled strong bump.
[B-04] Body is currently fitted and frozen until stage 3; do not touch body controls during hair
  or face work (L-19).

[V3-08.6] CLOTHING FACTS
[C-01] Sari: dark navy / charcoal-blue body, broad maroon/burgundy border with narrow
  gold/tan woven stripes along the border; pallu draped over the LEFT shoulder, hangs down the
  left side of the back in the back view, its free end has the broad maroon-and-gold striped
  border; lower hem and lower wrap also show the maroon/gold border (P38, P41).
[C-02] Blouse: fitted maroon, short/elbow sleeves, soft V/scoop front neckline, deep scoop/U
  back neckline; narrow strip of lower-back/midriff skin visible above the sari in back view
  and at the sides (P38, P41).
[C-03] Fabric finish: dry, soft sheen; not soaked; wrinkle study from P38/P41 only. Wet sari
  page P40 forbidden as target.
[C-04] Sari drape geometry: pallu crosses left shoulder, falls down the back; pleats at front
  waist; garment covers to ankles, feet bare.

[V3-08.7] ACCESSORY FACTS
[A-01] Thin gold bangle(s) on the LEFT wrist (P38, P41).
[A-02] Small silver dangling earrings, jhumka-like, both ears (P39, P38, P41).
[A-03] Small round maroon bindi between brows (P39).
[A-04] No necklace, no nose jewellery visible (P38, P39, P41).
[A-05] Bare feet (P38, P41).

[V3-08.8] WHAT THE PAGES DO NOT SHOW (so never claim them as reference)
[FUT-00.1] No top-down view of the head.
[FUT-00.2] No true 90 degree lateral face closeup; profiles exist only as full-body side views
  in P38 and P41, so nose shape is read there, skin surface detail from P39.
[FUT-00.3] No back-of-head closeup; bun and nape read from full-body back views; zoom carefully.
[FUT-00.4] No wet look target; no rain target.
[FUT-00.5] No character turnaround at other ages or expressions required now; ignore pg-000 to
  pg-037 and pg-042 to pg-045 for this character unless the owner says otherwise.

[V3-09] DETAILED STAGE PLANS
[STAGE-1] STAGE 1 HAIR (CURRENT STAGE)
[STAGE-1.0] Scope: guide layout, copy layers, hair mesh, PBR hair, hair lighting fit, hair
comparison views (front, both profiles, back, three-quarter, top). Do not touch face sliders,
skin material, body or clothing except where an annotation proves a face/skin defect is visible
in passing (then just log it as D-21 etc., do not fix during stage 1 unless the owner says).
[STAGE-1.1] Acceptance gates for stage 1 (all must pass together):
  [G-HAIR-1] No fringe: front strands rise from hairline up and back; forehead clear.
  [G-HAIR-2] One narrow part only; no channels or troughs from the top; crown silhouette smooth.
  [G-HAIR-3] Crown close to skull; lift only front/crown modest; sides flat and close; no shelf
    above the ear; no ear-level puffs.
  [G-HAIR-4] Ear fully exposed; hair passes over ear root and tucks behind; zero curve points
    inside ear, jaw or neck [G-PEN].
  [G-HAIR-5] At most one thin fine wisp per side; zero heavy locks/sideburn slabs.
  [G-HAIR-6] Behind ear covered; nape tidy with short wisps; no clumped cluster on bare neck.
  [G-HAIR-7] Bun low, compact, small-to-medium, coiled, centred, below ear top, modest
    projection; ratio within 10 percent [G-BUN].
  [G-HAIR-8] Coverage probe: zero uncovered cells above the hairline band [G-COVERAGE].
  [G-HAIR-9] Penetration probe: zero points inside body mesh [G-PEN].
  [G-HAIR-10] Material locked values; colour reads near-black with restrained sheen [H-13].
  [G-HAIR-11] Montages match reference pages in camera angle and framing and pass vision.
[STAGE-1.2] DEFECT REGISTER FOR STAGE 1 (one structural change per pass; do not work on two
defects at once unless a change necessarily fixes both and you say so):
  [D-11] Crown channels and troughs (top view [ANN-02], front crown [ANN-01] A).
    Observed: several long light troughs between sub-clump ropes from front hairline to bun,
    plus jagged upright tufts. Root cause hypotheses (test in this order, one per pass):
      a) sub_clumps splits too many ropes over the crown: sub_clumps=7 base, 4 outer, 4
         temple; the gap between rope centres grows over the vertex where guides converge and
         then fan; test lowering sub_clumps to 3 or 2 and raising k per guide to keep strand
         count, judged on TOP render, not only front.
      b) guide roots spacing near the centre: the pair at +-1.6 deg and the skipped or shifted
         neighbouring guides leave a wedge; test a small extra pair at +-4 deg rooted at
         hairline but swept sideways over the vertex (careful: do not reopen centre tuft; the
         pass 16 widow peak came from centre-crossing guides with too-vertical path).
      c) length_var truncation tips: pass 15 found lower length_var smoothed ends; keep low.
      d) outer layer wave 6 mm: a wave at the vertex lifts single ropes above neighbours making
         a channel look; test wave 0 on crown band (or exclude outer from top via az? no, keep
         wave small globally).
      e) part swirl and crossover: pass 21 swirl 20 opened two side-swept masses; pass 22 24
         plus centre cross closed the seen cleft but top channels remain: re-test swirl for
         near-centre guides as side sweep without gap in between; the crossover pair may be
         creating the long trough where it crosses. Look at top render before and after.
    Gate: [G-TOP], [G-COVERAGE], vision on top + front montage.
  [D-12] Crown outline spikes (profile/front; [ANN-01] A).
    Observed: upright jagged clump tips along top silhouette. Causes: rope ends truncated
    mid-crown by length_var (reduced pass 15), fuzz at front (limited to az 60 pass 17, still
    wisps at hairline only), outer wave lifting ends, sharp sub-clump cones. Fixes to test:
    taper tips finer, shorten length_var further on outer, reduce outer spread, and rely on
    base ropes for silhouette; keep fine flyaways only as a few placed strands (H-04 allows
    very fine flyaways).
    Gate: vision on profile and front outlines; no tuft above 2 percent head height.
  [D-13] Temple/sideburn slab and second heavy lock (all four annotations; [ANN-01] B, [ANN-03]
    1, [ANN-04] 2 and 3).
    Observed: thick dark sideburn lock hanging in front of the ear, plus the tendril rendered
    as a second heavy lock; bare cheek strip flagged between. Root causes: the explicit
    tendril guide from temple (az 64-ish, el 14) duplicated in temple layer az_keep 55..92 at
    k 45, plus temple roots and side roots converging at ear level; copy spread around a
    2.1 mm guide still fills a wide band; outer layer copies every second guide include the
    tendril and temple roots.
    Fix plan: remove the heavy tendril guide from the bulk layers (exclude by az_keep of base
    impossible for one guide: better split layers, or shrink tendril guide radius to hairline
    fine and remove from outer/temple layers by adding az_keep exclusion support or a second
    layer with narrower az), cut temple layer k, reduce temple roots to baby-hair lengths at
    az 70-80 el 16-20, keep the above-ear sweep at zero shelf. Then render exactly one thin
    wisp if retained per H-05.
    Gate: [G-HAIR-5], vision on profile/front/top at ear level.
  [D-14] Behind-ear bare skin and patchy nape (annotations pass2).
    Observed: skin visible at mastoid; sparse clumped wisp loops on neck. Root causes: bridge
    guides and low-band guides were raised from el 6-8 to el 12-13 and el 2 to el 6 in pass 20
    to kill the ear-level shelves, which uncovered the lower mastoid; low fillers absent behind
    ear at el 0-8; nape loops are single thin guides with no backing continuous hair.
    Fix plan: separate "ear-level shelf" (bad, fixed by raising roots) from "behind-ear cover"
    (needed at el 0-10 BEHIND the ear, az 104-135): add guide roots behind the ear only at
    az >= 104 (behind ear axis), el 2-8, that sweep to bun along scalp; keep front-of-ear az
    untouched. For nape: add a low continuous nape band (guides az 140-180 el -5 to 5) under
    the bun, plus a few placed short S-wisps, not random fuzz; the wisps should be finer and
    shorter.
    Gate: [G-COVERAGE], [G-PEN], vision on three-quarter and back.
  [D-15] Bun size and structure (not annotated; fact H-10, H-11).
    Observed: bun_radius 0.034 m with 10-clump spiral plug; earlier V1 called it medium-large;
    actual reference compact small-to-medium. Fix plan: measure reference bun width/head width
    at P41 back crop [PROC-07]; set bun_radius to match; verify bbox width in render via
    silhouette measure; check union reads as coil from back/side.
  [D-16] Hair colour/finish regressions: never change locked PBR; if a pass looks grey, check
    world/light not material; locked values at [CODE-MAT-HAIR].
  [D-17] Hair camera mismatch: all prior hair renders used fixed yaw 0/90/180 and crop 0.24;
    for reference comparison build dedicated matched views per [PROC-01] and record lens,
    distance, yaw, pitch; do not use the old portrait rig numbers as reference-angle evidence.
  [D-18] Fuzz/baby hair at hairline: P39 shows soft irregular baby hairs at the hairline; our
    fuzz layer exists but axe to az 60 (pass 17). Keep as short hairline fine layer only at
    front; verify not visible at crown/back.
  [D-19] Ear-level wisps below ear: the reference has clean ear and soft nape; our low loops
    near jaw in early renders were the seam artifact; check with [G-PEN].

[STAGE-2] STAGE 2 FACE AND SKIN
[STAGE-2.0] Precondition: stage 1 locked or owner explicitly says start face; do not touch
body. Face must be judged only as full look (skin, brows, dark iris) and compared at matched
camera to P39 (front closeups) and P38/P41 profiles (nose line). Never judge a face from a
bald browless render; never push sliders from zero (L-10).
[STAGE-2.1] Gates:
  [G-FACE-1] Profile line matches P38/P41: straight bridge with at most slight convexity,
    rounded soft neutral/slightly down tip, moderate projection; no bulbous tip; chin modest,
    soft jaw, slender neck; lips medium-full.
  [G-FACE-2] Front face matches P39 panel 1: oval/round, full soft cheeks, medium-high smooth
    forehead, small rounded chin, soft jaw; proportions (eye line, nose base, mouth line).
  [G-FACE-3] Brows natural dark softly arched, not slabs, not sparse.
  [G-FACE-4] Eyes dark brown iris, normal lids, no staring sclera.
  [G-FACE-5] Skin tone DeltaE gates [G-TONE], [G-TONE-NECK].
  [G-FACE-6] Skin texture fine pores, subtle redness inner cheeks/nose, matte-dry soft T-zone
    sheen; no coarse pebbling, no red-orange blotch; pixel-scale crop comparison.
  [G-FACE-7] Accessories on face present: bindi maroon small centred; silver dangling earrings
    both ears (may be stage 4 if owner prefers, but note in report).
  [G-FACE-8] Face landmark RMS and silhouette gates [G-FACE], [G-SIL].
[STAGE-2.2] Defects:
  [D-21] Nose bulbous/heavy: current profile pass 20 wrong; fix via GNM geometry integration
    (NOT slider stacking); compare profile montage to P38/P41 crops at matched scale; measure
    tip projection relative to lip line and nasal root.
  [D-22] Cranium/ear shape: prior CharMorph slider fit produced tall wide cranium and big
    protruding ears; target oval, ears normal, soft jaw; fix via GNM geometry.
  [D-23] Brows: current mind_eyebrows_14 reads as thick black pasted slabs; replace with
    natural dark soft arch asset or rebuild strand cards; check P39 brow thickness ratio to
    eye height (about 0.25 to 0.35).
  [D-24] Iris colour: pale grey-green/hazel currently; must be dark brown; fix eye material
    colour; check in full look montage.
  [D-25] Skin tone too orange/red, cheek to neck mismatch: fix material/maps and lighting
    bounce; measure Lab proxies [PROC-05]; current face neck mismatch was lighting (cm_bounce
    fixed pass earlier), keep cm_bounce; compare cheek and neck patches to reference.
  [D-26] Skin micro-texture too coarse pebbled bump: reduce normal/bump strength and map
    detail; target fine pores at inner cheek/nose; compare 100 percent crop.
  [D-27] Lips: check medium-full, slightly fuller lower lip, soft bow, natural rose-brown;
    measure lip height/width against P39.
  [D-28] GNM integration: existing files in /home/riju279/.hermes/cache/scratch/gnm-research/
    face/: face_landmarker.task, landmark_bary.json (468 landmarks barycentric on mesh),
    fit_face2.py (coordinate descent over 58 face controls to ref panel 1 of P39), fit_face2.log
    (rms 2.28 to 1.60 px, IOD 0.0204 to 0.0143, 58 controls), final_controls.json. The slider
    head cannot reach the identity: bring GNM fitted geometry in as geometry or transfer fit
    weights to CharMorph head; document the transfer math; do not re-run P1 slider stacking.
  [D-29] Seam behind ear down neck previously blamed on skin: prove with skin_audit and bare
    head render; it was hair penetration; keep [G-PEN].

[STAGE-3] STAGE 3 BODY AND FIGURE
[STAGE-3.0] Precondition: stages 1 and 2 locked. Body unchanged until then.
[FUT-3.1] Build matched-camera renders for front, left profile, right profile, back against
P38 and P41 turnarounds; measure silhouette IoU per view and height ratio; report.
[FUT-3.2] Check proportions: shoulder width, waist, hips, leg length, head size ratio; compare
to reference pixel proportions at same view; do not eyeball only.
[FUT-3.3] Skin continuity across body, arms, feet; same tone as face; compare Lab patches.
[FUT-3.4] Any body change is one pass with montage and numbers; never while hair/face open.

[STAGE-4] STAGE 4 CLOTHING AND ACCESSORIES
[STAGE-4.0] Precondition: stage 2 locked. Own project with own reference study; dry look only.
[FUT-4.1] Model sari with pallu over left shoulder hanging down the back, maroon/gold border,
navy body, pleats; blouse maroon fitted short sleeve scoop front deep U back; bare feet.
[FUT-4.2] Accessories: bindi, silver dangling earrings, gold bangle left wrist; no necklace
or nose jewellery.
[FUT-4.3] Fabric finish dry soft sheen; never use wet page pg-040.
[FUT-4.4] Gates: matched montages at front/profile/back; silhouette IoU; vision.

[STAGE-5] STAGE 5 FINAL FULL MATCH
[FUT-5.1] All stage gates pass; all [ANN] marks resolved; all montages pass; owner sees live
Blender scene and montages; then done. Nothing earlier is called done.
[V3-10] VERIFICATION PROCEDURE HANDBOOK (EXACT STEPS, COMMANDS, THRESHOLDS)
[V3-10.1] Golden rule of evidence: every claim of match is a pair
   (a) the montage image: left = crop of the actual reference page, right = our render,
       same view, same head height, view label burned into the image; and
   (b) the number block for that view from the procedures below.
  A render, a crop or a number alone is never evidence. The agent must open the reference image
  with vision at the start of each judgement; it must not rely on its memory of the image or on
  any written summary including this file.
[V3-10.2] Where comparisons are stored:
  /home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/compare/
  Subfolders: refcrops/ (reference crops + sidecar .json geometry), renders/ (our renders at
  matched cameras), montage/ (final side-by-side panels), numbers/ (json and md logs).
  File naming: <stage>_<view>_<refpage>_<pass>.png, e.g. hair_front_p039_pass23.png,
  hair_left_p041_pass23.png.
  Sidecar rule: every reference crop has <name>.json with keys: source_page, source_px size,
  crop_box [x0,y0,x1,y1], view, notes. Every montage has <name>.json with: ref_crop, render,
  camera (yaw,pitch,lens,dist), gate numbers, vision verdict text date.

[PROC-01] CAMERA MATCH PROCEDURE (do this before rendering any comparison)
[PROC-01.1] Identify the reference view family: front, left profile, right profile, back,
three-quarter downcast (P39 right-side panels). For a full-body page each figure is a panel;
crop the panel around the head with enough margin (PROC-02).
[PROC-01.2] Set the camera on the subject head:
  - target point: centre of the head bounding box at ear-eye height (use the character mesh
    bounding box of head region; for our scene the head is around z 1.52 to 1.68, adjust by
    measurement, never assume);
  - yaw: front = 0 deg toward the face; left profile = +90 deg (camera on the character's left
    side looking at right side of image as reference panel shows); right profile = -90 deg;
    back = 180 deg; three-quarter = +-30 to 45 with downward pitch per reference panel;
  - pitch: 0 deg for full-body panels (camera about chest height looking level); for P39
    downcast panels match tilt by landmark geometry (iris position in eye opening) not guess;
  - lens: 85 mm full frame for head closeups (P39 style, compressed portrait), 50 to 70 mm for
    full-body panels to match perspective; state lens in report;
  - distance: set so head height (top of hair to chin) occupies the same fraction of frame
    height as the reference crop (measure crop head pixel height / crop pixel height; set
    render camera distance so our head height fraction equals it within 2 percent);
  - resolution: render at least 1024 px on the long side for head comparisons; record res and
    samples (64 spp or more for tone checks, 32 spp acceptable for silhouette checks);
  - engine: Cycles CPU for all evidence renders; never GPU while another GPU user exists;
  - world/light: use the neutral gray studio matching the reference pages (flat gray
    background, soft frontal/overhead key with gentle fill, no coloured rim). The scene's
    cm_studio_world and key/fill/rim/bounce set may stay for beauty renders; for reference
    comparisons build a neutral comparison rig: key large soft at camera-left 45 deg above,
    fill large soft camera-right lower, world grey 0.38, no strong rim; record the rig.
[PROC-01.3] Verify the camera by overlaying the render head silhouette on the reference crop
head silhouette: centroid alignment, height match 2 percent, IoU reported. If IoU is under
0.72 before any geometry judgement, the camera or crop is wrong: fix the camera first.
[PROC-01.4] Save camera parameters in the montage sidecar JSON and in the pass report:
yaw, pitch, lens, distance, camera height, head height fraction, resolution, samples.
[PROC-01.5] Old fixed portrait renders (size 0.24, 768 px, 32 spp, yaw 0/90/180, camera
cm_portrait_cam) are beauty/regression renders only; they are NOT matched-camera evidence and
may not be used to claim a reference match.

[PROC-02] REFERENCE CROP PROCEDURE
[PROC-02.1] Open the page; identify the panel boxes by inspection and record them. Do not
trust old numbers blindly: pages are 1344x756; P39 grid is 3 columns x 2 rows of about 435x361
cells with slight offsets; P38 and P41 have four figures side by side.
[PROC-02.2] Crop with ImageMagick and upscale with Lanczos only for reading, keeping the
original crop file as the comparison source:
  mkdir -p ~/.hermes/cache/scratch/charmorph_agent_test/out/compare/refcrops
  convert ~/.hermes/cache/scratch/gnm-research/pdf/img/pg-039.png \
    -crop 435x361+14+18 +repage \
    ~/.hermes/cache/scratch/charmorph_agent_test/out/compare/refcrops/p039_panel1_front.png
  (for other panels measure offset by viewing the page; write the box into the sidecar json)
[PROC-02.3] For each crop write sidecar <name>.json as in V3-10.2 with source_page absolute.
[PROC-02.4] Head-only crops for comparison: crop tight to hair top to chin, keep 10 percent
margin; record numbers.

[PROC-03] MONTAGE BUILD PROCEDURE
[PROC-03.1] Scale the reference crop and our render so head pixel height is equal; place
reference LEFT, render RIGHT with a 12 px grey gutter; add a top strip label with view and
pass and reference page filename using ImageMagick -pointsize; save PNG.
[CMD-MONTAGE]:
  convert \( /path/refcrop.png -resize x768 \) \( /path/render.png -resize x768 \) \
    +append -gravity north -background '#202020' -splice 0x28 \
    -pointsize 18 -fill white -annotate +8+20 "REF left | RENDER right : <view> pass<N>" \
    out/compare/montage/<name>.png
[PROC-03.2] If both heads are not the same height after montage, fix head-height fraction and
redo; do not judge a mismatched-scale pair.
[PROC-03.3] Vision read the montage file itself (not the bare render): ask specifically for
every [H] or [F] fact in scope for the view; require the answer to state pass or list exact
mismatches with location in image. Save the verdict text into the montage sidecar and paste a
short version in the report.

[PROC-04] SILHOUETTE IoU PROCEDURE
[PROC-04.1] Inputs: reference crop (studio gray background, subject) and our render on the
same flat background. Segment subject: convert to grayscale, background estimate from corners;
mask = pixels differing from background beyond threshold (e.g. abs diff > 12/255) and
morphology close; for hair-only silhouette restrict to hair colour region and head box.
[PROC-04.2] Align masks by head bounding box: scale both to same head height, translate
centroids to common origin; compute IoU = intersection / union of binary masks.
[PROC-04.3] Report IoU per view; gate [G-SIL] target >= 0.92 for hair silhouette on the front
and profile comparisons, >= 0.90 for full-body turnarounds in stage 3. IoU is necessary but not
sufficient.
[CMD-IOU]:
  uv run --with pillow --with numpy --with scipy python - <<'EOF'
  from PIL import Image; import numpy as np
  def mask(p):
      im=np.asarray(Image.open(p).convert('RGB')).astype(float)
      bg=np.median(np.vstack([im[:8].reshape(-1,3), im[-8:].reshape(-1,3), im[:, :8].reshape(-1,3), im[:, -8:].reshape(-1,3)]),axis=0)
      m=(np.abs(im-bg).sum(2)>36); return m
  # ... bbox align, IoU ...
  EOF
  (record results under out/compare/numbers/iou_<view>_<pass>.json)
[PROC-04.4] Check the procedure once with a deliberately wrong image (e.g. flipped render) to
confirm IoU drops; log sensitivity.

[PROC-05] SKIN TONE MEASUREMENT PROCEDURE (LAB, DELTA E)
[PROC-05.1] Patches: cheek (on the cheekbone under the eye, mid-cheek, avoiding lips/hair/
shadow), neck (side of neck mid-height), and for stage 3 arm inner flat region and foot.
Record patch boxes in sidecar json each time; for our render pick the analogous coordinates by
landmark or by fixed proportion of the head mask and save box.
[PROC-05.2] Convert sRGB 8-bit to CIELAB (D65, standard observer). Take median L*a*b* over
patch pixels inside a small disk radius 8 to 16 px; take robust mean.
[PROC-05.3] Compute DeltaE2000 between reference patch median and render patch median.
  Gate [G-TONE]: mean DeltaE <= 5 and p95 <= 10 over cheek + neck patches for face; for body
  patches mean <= 6 and p95 <= 12. Report L*a*b* values and both DeltaE numbers. Also report
  plain mean RGB for readability.
[CMD-LAB]:
  uv run --with pillow --with numpy --with scikit-image python - <<'EOF'
  from PIL import Image; import numpy as np
  from skimage.color import rgb2lab, deltaE_ciede2000
  # define patch boxes, median rgb, convert, deltaE
  EOF
[PROC-05.4] Lighting fairness: compare only under the same neutral comparison rig as reference
pages (flat grey world, soft frontal key plus fill, no color rim). If comparison lighting
differs, tone numbers are invalid; state rig in report.

[PROC-06] FACE LANDMARK PROCEDURE
[PROC-06.1] Existing tools: /home/riju279/.hermes/cache/scratch/gnm-research/face/face_landmarker.task,
landmark_bary.json (468 landmarks barycentric on mesh), fit_face2.py, fit_face2.log,
final_controls.json. Reuse; do not rewrite unless a documented parameter is needed.
[PROC-06.2] For a render: detect 468 landmarks on our matched-camera front render and on the
P39 panel 1 crop; similarity-align (Procrustes) our points to reference; compute weighted RMS
in pixels and per-region errors: brow band, eyes, nose width/tip, mouth, jaw contour, chin.
[PROC-06.3] Gate [G-FACE]: global weighted RMS <= 1.5 px at the same head pixel height as the
2.28 -> 1.60 px earlier fit log (that log was a fit-metric; render check must be separate);
per-region nose error <= 2.0 px and jaw/chin <= 2.5 px. Report all errors and the alignment
scale. RMS alone never locks face; it accompanies montage vision.

[PROC-07] BUN AND PROPORTION MEASURE PROCEDURE
[PROC-07.1] On the reference back panel (P38 or P41): segment light background vs subject;
head mask width W_head at ear level (max width across head incl. ears); bun mask bounding box
width W_bun and height H_bun; ratio r_bun = W_bun / W_head. In profile: head depth D_head from
nose tip to back of head; bun depth D_bun behind head silhouette; ratio. Record reference
values here after measuring (do not guess).
[PROC-07.2] On our back render with matched camera: measure same ratios by mask; compare.
  Gate [G-BUN]: r within +-10 percent relative; also H_bun / W_bun shape similarity report.
[PROC-07.3] For body silhouettes [STAGE-3]: shoulder width / head width, waist width / head
width, hip width / head width, total height / head height at matched view; compare same way.

[PROC-08] HAIR PROBES (COVERAGE AND PENETRATION)
[PROC-08.1] Coverage probe: call agent_api hair_coverage_probe with default bins; report
hole_count and count of holes with elevation >= hairline band; pass only if zero above el 8
(see PASS-20..22 numbers); if bin defaults change, state parameters.
[CMD-PROBE-COVER]:
  cd ~/.hermes/cache/scratch/charmorph_agent_test && .venv/bin/python - <<'EOF'
  import sys; sys.path.insert(0,'.'); import bcall
  r=bcall.call("hair_coverage_probe"); h=r["holes"]
  print("holes", r.get("hole_count"), "above8", len([x for x in h if x[1]>=8]))
  EOF
[PROC-08.2] Penetration probe: call hair_penetration_probe(step=8) which uses radial outward
direction from the centroid of sampled hair points against a BVH nearest-surface test; report
inside_total per layer; pass only zero. Do not use the old normal-sign version (it inverted on
flipped normal patches, see L-08).
[PROC-08.3] Top-view channel inspection: render top perspective at matched head height on
flat background; segment hair mask; scan for long low-intensity valleys exposing lighter
scalp; report count of valleys longer than 10 percent of head depth; target 1 (the part).
Also visually inspect with vision and list the count and locations.

[PROC-09] GATE SENSITIVITY AND FAILURE CHECK
[PROC-09.1] For every new gate, demonstrate it can fail: run it on a known wrong case once
(flipped image, earlier pass render, or a created offset) and record the wrong value. A gate
that never fails is not a gate.
[PROC-09.2] If a numeric gate passes while vision fails, or vice versa, stop and diagnose the
gate before another geometry change: write one paragraph saying what the gate measures and
why it misses the visible defect; then fix the gate or the structure accordingly. Never
average the two into "mostly passing".
[PROC-09.3] Gate defaults in this file are targets; when the owner sets a stricter number, his
number wins and is recorded.

[G-01] GATE-MONTAGE: no montage with matched camera and equal head height means no verdict.
[G-02] GATE-VISION: a vision read of the montage against the actual page must state pass or
list mismatches; no vision pass from memory.
[G-03] GATE-COVERAGE: 0 uncovered cells above el 8 (hairline band); hole count reported.
[G-04] GATE-PEN: 0 curve points inside body mesh (step 8, depth 1.5 mm, radial test).
[G-05] GATE-TOP: channels/troughs from top = 1 narrow part line only; no long light troughs.
[G-06] GATE-SIL: hair/head silhouette IoU >= 0.92 (stage 1/2); body silhouette IoU >= 0.92
(stage 3) at matched camera; per view reported.
[G-07] GATE-TONE: cheek & neck DeltaE2000 mean <= 5, p95 <= 10 under neutral rig.
[G-08] GATE-TONE-BODY: body skin patch mean <= 6, p95 <= 12.
[G-09] GATE-FACE: weighted landmark RMS <= 1.5 px global; nose <= 2.0 px; jaw/chin <= 2.5 px.
[G-10] GATE-BUN: bun width/head width ratio within +-10 percent of reference-back measurement;
shape report.
[G-11] GATE-FULLLOOK: face renders always include skin, brows, dark brown iris; otherwise
no face verdict.
[G-12] GATE-STAGELOCK: montage + vision + numbers + owner having seen the state all pass;
record the exact files and the owner acknowledgement line in the pass report.
[G-13] GATE-SIL-CAMERA-VALID: camera validity check IoU >= 0.72 on head silhouette alignment
before judging geometry; below that fix camera/crop first.
[G-14] GATE-PART: front hairline part line is one narrow line; width at hairline <= 4 percent
of head width; no widening over crown (top-view width <= 4 percent head width at vertex).
[G-15] GATE-WISP: wisp group width at cheek <= 0.06 IPD; zero heavy locks.
[G-16] GATE-HAIRLINE: no fringe: no strand below hairline level over the forehead; front
strands leave hairline upward/backward; verified profile + front.
[G-17] GATE-EAR: ear fully exposed in both profiles; zero hair points inside ear/neck (pen).
[G-18] GATE-BEHIND-EAR: no bare skin patch at mastoid in profile/three-quarter; coverage pass.
[G-19] GATE-NAPE: nape hairline clean soft edge; number of clumped loops <= 2 short wisps; no
cluster; vision + back render.
[G-20] GATE-FABRIC-DRY: clothing comparison uses P38/P41 only; P40 forbidden; any wet sheen
ref goes to fail.

[V3-11] RENDER, COMMIT AND BRIDGE COMMANDS
[CMD-BRIDGE-START] (background, from sandbox):
  cd ~/.hermes/cache/scratch/charmorph_agent_test && rm -f bridge_ready2.json && \
  BLENDER_USER_CONFIG=$PWD/cfg BLENDER_USER_SCRIPTS=$PWD/scripts \
  CHARMORPH_BRIDGE_READY=$PWD/bridge_ready2.json .venv/bin/python bpy_bridge.py
  then wait loop: for i in $(seq 1 90); do [ -f bridge_ready2.json ] && break; sleep 2; done
[CMD-BRIDGE-SYNC] after any agent_api.py edit:
  cp ~/Documents/code/CharMorph/agent_api.py \
    ~/.hermes/cache/scratch/charmorph_agent_test/scripts/addons/CharMorph/agent_api.py
  kill the bridge (process_manage kill, may need two calls), start again, wait ready.
[CMD-RUN] run the driver and read the summary lines:
  cd ~/.hermes/cache/scratch/charmorph_agent_test && .venv/bin/python run_copies.py \
    > /tmp/run_copies_flow<N>.log 2>&1; \
    grep -E "clumps:|base:|outer:|fuzz:|temple:|mat:|FAILED|Error" /tmp/run_copies_flow<N>.log
[CMD-PROBES] coverage + penetration as in PROC-08.
[CMD-GIT] commit and push every working pass:
  cd ~/Documents/code/CharMorph && git add agent_api.py run_copies.py docs && \
  git commit -m "<stage> pass <N>: <one structural change> ..." && \
    git push origin agent-mcp-upstream
[CMD-SHOW] showing the owner an open Blender file (only when he asks):
  save scene with agent_api save(path); copy to a stable path; pack textures via a bpy python
  run (bpy.ops.file.pack_all, count unpacked images = 0); then launch flatpak Blender with
  display env from a Firefox process (DISPLAY, WAYLAND_DISPLAY, XDG_RUNTIME_DIR,
  DBUS_SESSION_BUS_ADDRESS, XDG_SESSION_TYPE) as a tracked background process:
  flatpak run org.blender.Blender <file.blend>
  Check log for "Read blend" and process alive; never edit a .blend a live GUI window holds;
  never launch two windows on the same file.
[CMD-CROPS] see PROC-02. [CMD-MONTAGE] see PROC-03. [CMD-LAB] see PROC-05. [CMD-IOU] see PROC-04.
[CMD-FREEZE-HAIR-COUNTS] record per layer after each run: curves, points, k_per_guide,
sub_clumps, spread, wave_spine, length_var, az_keep, min_clear; write into report numbers.

[V3-12] FAILURE AND LOOP LEDGER (PASSES 1 TO 22, WITH PERMANENT GUARDS)
[L-01] Tuning numbers on the same broken structure.
  Symptom: repeated lift/spread/k/wave sweeps; renders changed silghtly, defect stayed.
  Root cause: defect was structural (guide layout, rope split, layer role) not a scalar.
  Fix: one structural change per pass; no more than two scalar tweaks on the same structure.
  Guard: before changing a scalar, write the cause hypothesis; if cause is layout, add/remove/
  reshape guides or split/merge layers. Ledger entry required in commit message.
[L-02] Judging from a non-matching camera.
  Symptom: profile renders used fixed yaw 90, cropped 0.24; comparison claims made; the
  reference profile is full-body at different perspective and framing.
  Root cause: convenience rig reused as evidence.
  Fix: PROC-01 camera match and montage per view.
  Guard: no reference-match verdict without montage sidecar listing camera yaw/pitch/lens/dist
  and head height fraction.
[L-03] Front-only verification.
  Symptom: passes 13 to 22 declared crown smooth from front while top view had channels
  (owner [ANN-02]) and back/nape bare (owner [ANN-03]).
  Root cause: vision was asked only on front and profile renders.
  Fix: per-pass view set: front, left profile, right profile, back, three-quarter, top
  (inspect at least; judge with montage where reference exists; top by rule).
  Guard: report must list all six views with either verdict or "not judged".
[L-04] Written summary treated as reference.
  Symptom: V1 4.3 facts taken from pg-040 profile (wet) and from memory; bun described
  medium-large, tendril stated with confidence; owner asked "Did you compare with the actual
  master reference?"
  Root cause: text trusted over images; wet page used as flow study.
  Fix: V3 fact register read from P38/P39/P41; page opened each judgement; conflicts logged.
  Guard: every fact quoted in report carries its fact ID and page path; if no page supports
  it, it cannot be quoted.
[L-05] Wrong cause named for lateral shelves.
  Symptom: pass 18 thought temple roots caused ear-level shelves; raised them, shelves
  remained; pass 20 found bridge and low-band roots at el 6-8 / el 2 were the source; raising
  them fixed the shelf but uncovered the mastoid (later D-14).
  Root cause: diagnosis by analogy without isolating the offending guides (no per-guide
  contribution check).
  Fix: when a local defect is seen, identify which guide/layer creates it: hide layers by
  prefix one at a time (hide_objects) or check guide list near the defect coordinates.
  Guard: every "cause" claim in a report names the object or guide whose removal proves it
  (one isolation render or probe).
[L-06] Fix one thing, reopen another (oscillation).
  Symptom: centre gap skip 9 -> cross-over guides -> widow peak -> shift +-5.5 -> centre pair
  +-1.6 -> radial spike fan -> swirl 20 -> apex gap -> swirl 24 + crossover -> cleft closed but
  top channels remain; fuzz az 86 -> az 60 -> temple puffs; shelves fixed -> mastoid bare.
  Root cause: local patches to a system with coupled constraints; each patch had no global
  check across the six views and the top rule.
  Fix: define the target invariants first (one part, no channels, smooth crown, covered
  behind ear, tidy nape, no slab wisp, compact bun) and run the full view set + top rule after
  every structural change before judging success.
  Guard: [CHK-VIEWS] all six views in each pass; no "fixed" unless all invariants hold or the
  remaining failures are listed.
[L-07] Numeric proxy as success (landmark RMS 1.6 px while render wrong).
  Symptom: face fit looked numerically good but render was tall cranium, protruding ears,
  wide flat nose, thin lips, weak chin.
  Root cause: 2D landmark RMS collapsed 3D error and slider family could not express identity;
  judged number not montage.
  Fix: GNM geometry integration; full-look montage against P39; [G-FACE] plus vision.
  Guard: a number never locks a stage; montage vision required; if number passes and vision
  fails, diagnose gate (PROC-09).
[L-08] Normal-sign clamp/probe inverted on flipped normals.
  Symptom: penetration probe reported 261 to 276 inside regardless of raising min_clear
  from 1.2 to 2.2 mm, same coordinates; clamp pushed points inward.
  Root cause: mesh normal flipped on a back-scalp patch; clamp and probe both used normal sign.
  Fix: radial outward from hair-centroid for clamp and probe (pass 14: penetration 0).
  Guard: when a gate value does not change after parameter changes, suspect the gate formula
  not the geometry; write a test on a known-inside point.
[L-09] Skin seam blamed on paint.
  Symptom: dark jagged band behind ear down neck read as burned vertex paint.
  Root cause: hair curves penetrating neck/jaw; skin data clean (skin_audit proved).
  Fix: hide hair, bare render; penetration probe; clamp.
  Guard: skin suspicion -> skin_audit + bare head render first; never paint or paint-fix.
[L-10] Face control stacking from zero.
  Symptom: script pushed chin height, protrusion, brow ridge, nose tip, lids to extremes;
  face "ugly", Greek nose, bushy brows, mixed features.
  Root cause: slider search without geometric target; CharMorph face parametrization can't
  reach identity; judged by feel.
  Fix: never re-run P1; use GNM fitted geometry; brows asset; measure profile.
  Guard: no set_controls face sweeps without an explicit geometric objective and a montage.
[L-11] Brows read as pasted black slabs.
  Symptom: mind_eyebrows_14 thick solid black; P39 natural arched.
  Fix: replace asset/hair system; judge full look.
  Guard: full look render required before any face judgement; brow band check in Proc 06.
[L-12] Numeric hair gates green while hair read as ugly (front view).
  Symptom: coverage 76 holes above16 zero; penetration zero; but top channels and slabs.
  Root cause: probes encode coverage/penetration only; no channel/gap/width metric.
  Fix: add [G-TOP], [G-WISP], [G-PART], [G-BUN], vision montage per view.
  Guard: a pass report must show both numeric and vision on each view; if only numbers, fail.
[L-13] Claiming success on a number alone / declaring improvement without montage.
  Guard: [V3-05.2] requires montages in every report.
[L-14] Wet reference as target.
  Symptom: V1 skin/face target was wet pg-040; owner rejected wet look.
  Fix: P38, P39, P41 only; wet pages forbidden list.
  Guard: every reference path in a report must be in the dry list; grep [REF-P040-WET].
[L-15] Body shots sent.
  Symptom: earlier session sent bare body renders; owner said don't.
  Fix: head crop only (size 0.24 old style, or matched head crops) until stage 3 asked.
  Guard: no full-body render delivery to owner until stage 3; internal turnarounds for stage
  3 only after lock and when asked.
[L-16] Wrong code / stale bridge.
  Symptom: re-run used old agent_api after repo patch; bridge held stale functions; random
  failures and empty logs when bridge not yet ready.
  Fix: patch repo -> copy to sandbox -> kill -> restart -> wait ready -> run.
  Guard: if a function behaves like old code, check sandbox copy hash vs repo before debugging.
[L-17] Old CharMorph Back1 hairstyle clipping neck.
  Symptom: look file contained hair key recreating cards; dark seam on neck.
  Fix: pop hair from look before apply_look; hide non-cm_hair hair objects.
  Guard: list scene hair objects each fresh session; ensure only cm_* hair.
[L-18] One-off scripts instead of the driver / tool.
  Symptom: new scripts for probes and checks; repeated code; confusion.
  Fix: agent_api extensions with documented params; run_copies as driver; ad hoc python only
  for image analysis with saved outputs.
  Guard: before writing a file, ask if an existing function/parameter covers it; if not, add
  a parameter to agent_api with docstring and commit.
[L-19] Changing body while hair/face open.
  Guard: body controls frozen; body edits only in stage 3 pass.
[L-20] Reinventing passed fixes (re-running known-failed structures).
  Symptom: repeats such as 37 wide guides, 105-233 dense parallel guides, k=120, no sub-clump
  ribbons, 12-30 mm waves on thin copies, keep_every 2 without replacement, root_hug 0.35.
  Fix: read the pass history in [V3-13] before designing a pass; name the old attempt if your
  new attempt resembles it and why it is different.
  Guard: each new pass references at least one [PASS-nn] entry as prior art or why not.
[L-21] Number of curves counted as quality.
  Symptom: 27k curves, 36k curves, 14.7k guides as headline; 37 guides gave fused cap, 300
  guides gave mat; count is not quality.
  Fix: pair counts with montage vision and silhouette; quality = reference match.
  Guard: counts are report numbers only, never a conclusion.
[L-22] Ignoring top view because no reference top image.
  Symptom: no top render was made for weeks; owner found channels by orbiting in his Blender.
  Fix: top render mandatory in every hair pass; judged by rule H-02/H-15.
  Guard: [CHK-VIEWS] includes top.

[V3-13] PASS HISTORY (WHAT WAS TRIED, WHAT HAPPENED, WHAT NOT TO REPEAT)
[PASS-01..05] Early guide hair: 37 wide guides fused cap; 105-233 parallel guides made towel or
mat; k 120 per guide glued; 8-16k thin copies without sub-clump made ribbons. Do not repeat.
[PASS-06..10] First great-circle comb arc(): removed fringe, flow up and back, ear exposed,
temple covered, neck clean. Lift 6 mm (was 22 mm uniform -> helmet). Established flow direction.
[PASS-11] min_clear clamp added (normal-sign version) + bun plug; penetration probe reported
73,440 inside points at one point, then reduced.
[PASS-12] 320 clumps, 14,652 guide points; 36,350 curves; penetration 261/209,546 (0.12
percent) residual; coverage holes 76, one above el 16; bun loose cluster with dark recess;
crown spiky.
[PASS-13] fuzz limited to az -86..86, outer wave 12 mm -> 6 mm? (see ledger: wave_spine 0.012
cycles 1.8), min_clear 1.2 -> 2.2 mm, bun plug 10 clumps radius 14 mm depth 0.9; penetration
stayed 276 same coords -> gate formula suspect (L-08); back view bun read solid first time.
[PASS-14] clamp and probe switched to radial-from-hair-centroid: penetration 0 (209,129
samples); arc lift 7 -> 4.5 mm; outer wave 6 mm cycles 1.5; profile clean; back crown spikes.
[PASS-15] length_var reduced base 0.35 -> 0.12, outer 0.55 -> 0.20: crown tufts fewer; top
channels still unseen because top not rendered.
[PASS-16] centre part experiments: skip |th|<4 -> 3 centre crossover guides over vertex:
apex closed but front widow peak tuft; lateral puffs observed front.
[PASS-17] dropped crossover guides; skip |th|<1.5; near-centre roots at 5.5 deg; fuzz az 60;
widow peak gone; back apex gap returned; lateral ear puffs remain.
[PASS-18] no skipped centre guides; pair at +-1.6 deg; temple roots raised el 15-22 (3 per
side): apex closed; coverage above el16 zero; front shelves persist; coverage count 74.
[PASS-19] base spread 0.75, outer spread 0.55 wave 3 mm, temple k 30 spread 0.45 wave 4 mm:
front shelves reduced modestly, still present; hairline thick groom-like edge.
[PASS-20] bridge guide roots el 6-8 -> 12-13; low-band behind-ear el 2 -> 6: ear/temple
shelves gone; side flat, ear exposed, tendril on cheek, low bun, nape wisp; coverage holes 81
all below el 8; penetration 0. Owner's open Blender showed top view channels and back balding
marks [ANN-01..04].
[PASS-21] arc() part swirl 20 deg for |az|<30: front crown fan reduced to two side-swept
masses; central dark cleft noted; coverage 82 holes above8=0; penetration 0.
[PASS-22] swirl 24 deg; centre pair |az|<4 crosses part at -14 deg: front cleft softened;
gates green; owner annotations: crown still clumped (profile), top has 7 channel loops, thick
sideburn slab flagged, behind-ear bare flagged, nose bulbous, skin pebbly red flagged.
[PASS-BASELINE] 2026-12-30: render_compare added (ortho head, neutral rig, yaw/pitch), crops
made from pg-038/039/041 with sidecars; baseline montages front/side/back built; vision:
crown rough clumped spiky, top 2 long troughs plus multiple gaps, sideburn slab, bun too
large, behind-ear skin exposed, face D-21..D-26 visible; penetration 0; coverage 82 holes
above8=0; head-height fraction and lens match still coarse (bbox scaling).
[PASS-23] D-11a test: base sub_clumps 7 -> 3 and k 63 -> 147 (intended keep strands per rope,
actual total base curves 20,538 -> 47,922). Result NEGATIVE: top channels worsened to 3-4
wider troughs with thicker bundles; front and back montages still slab/puffy/spiky; gates
penetration 0, coverage 82 holes above8=0; reverted run_copies to k 63 sub_clumps 7.
Lesson: fewer ropes with more strands each thickens each bundle and WIDENS the exposed gaps;
guide layout / layer azimuth distribution must be the cause of the top troughs, not rope
count alone. Logged for D-11 hypothesis order: test (d)/(e) next (outer wave on crown; part
swirl/crossover) and improve guide coverage over the vertex.
[PASS-24] D-11d test: outer layer wave_spine 0.003 -> 0.0 (outer locks lie flat, no wave), all
else baseline. Result PARTIAL: top view now shows two long pale troughs (one each side of the
central crossed locks) plus only short openings, zero true part lines, crown generally denser;
front/left/back montages still fail: broad trench part at front, corrugated crown with stiff
tufts, thick sideburn slab, oversized bun with bristly nape wedge, bare behind-ear skin, face
D-21..D-26 unchanged. Gates: penetration 0; coverage 82 holes above8=0. Keep wave 0;
next test D-11e: part swirl/crossover (arc() swirl and centre-cross) as likely cause of the
two flanking troughs; if top channels drop, restore a single narrow front part by geometry.
Numbers pass24: 326 guides, 14804 guide points; base 20538, outer 6520, fuzz 1344, temple
3480 (total 31882 curves); renders six views 768 px 16 spp ortho 0.30 neutral rig pass24.
[PASS-25] D-11e test: part swirl and centre-cross amplitude 24/-14 -> 0.0 in arc(), outer wave 0
kept. Result NEGATIVE on top: five long pale troughs/slots along the midline exposing scalp
with thin bridging locks (worse than pass 24's two); front crown shows harsh jagged centre gap
and spiky tufts, though side puffs read reduced/sleek in front and the sides have only flat
wisps; left/back still fail same D-12..D-15 list. Gates: penetration 0; coverage 81 holes
above8=0. Conclusion: the swirl was masking the radial guide gaps; guide layout over the
vertex, not swirl amplitude, is the root of the top channels. Reverted swirl to 24/-14 (keep
outer wave 0); next structural route is to add/reshape guide coverage over the vertex
(D-11b/guide layout) rather than further layer scalars.
Numbers pass25: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1316, temple 3420
(total 31794 curves); six views 768 px 16 spp pass25.
[PASS-26] D-11b test: front fan guides n_front 40 -> 56 (guides 342, +16 columns across the
vertex), swirl 24/-14 restored, outer wave 0. Result NEGATIVE: top still two long shallow
troughs one each side of the central interlaced braid crossing (same count as pass 24);
front crown still clumpy/spiky with hard hairline and slab sides; left/back unchanged
D-12..D-15. Gates: penetration 0; coverage 77 holes above8=0. Conclusion: adding fan columns
does not close the two flanking gaps; the gaps follow the crossed centre pair, so the swirl
crossing geometry is the producer. Reverted n_front to 40; next test D-11: centre pair swirl
-14 -> 0 (keep centre pair straight on the part; neighbours still swirl 24).
Numbers pass26: 342 guides, 15572 points; base 21546, outer 6840, fuzz 1372, temple 3330
(total 33088 curves); six views 768 px 16 spp pass26.
[PASS-27] D-11 test: centre-pair swirl amplitude -14 -> 0 (centre pair stays straight on the
midline, neighbours still swirl 24), n_front 40. Result NEGATIVE: top still two long pale
troughs flanking the central dark lock from upper crown to front hairline, read as two part
lines rather than one; front crown still segmented/spiky, slab sides, hard hairline; left
profile crown too tall with heavy sideburn slab and oversized bun; back crown too large with
pronounced central groove and oversized shaggy bun. Gates: penetration 0; coverage 82 holes
above8=0. THREE consecutive passes (25,26,27) failed to reduce the top trough count below 2:
per [V3-24.2] the swirl/guide-count family is closed. Reverted centre amp to -14 (pass 24
state: swirl 24/-14, outer wave 0, n_front 40). Next family: remove the swirl mechanism
entirely and redesign the vertex guide block (straight-back centre-part layout with a
dedicated narrow centre gap and explicit crown fill guides) in make_hair_clumps.
Numbers pass27: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1358, temple 3450
(total 31866 curves); six views 768 px 16 spp pass27.
[PASS-28] D-11 new-family test: swirl mechanism disabled entirely (if abs(theta)<30 and False)
with dense straight-back fan n_front 56, outer wave 0. Result NEGATIVE: top shows FOUR
principal long fore-aft light troughs through the mid-crown toward the front hairline, no
swirl; front is a dense upright fan of spikes with no part and harder receded temples; left
and back show tall domed crown with dense striated fan, oversized bun, exposed orange ears.
Gates: penetration 0; coverage 77 holes above8=0. Both single-mechanism families (swirl on,
swirl off) fail; troughs are produced by guide convergence/rope gaps over the crown, not by
swirl alone. Reverted to pass-24 state (swirl 24/-14, n_front 40, outer wave 0). Next family:
add a dedicated crown cover layer (new thin layer in run_copies, az_keep ((-30,30),), straight
back, sub_clumps 1, spread high, wave 0) to fill the grooves/part strip without touching the
underlying guide layout.
Numbers pass28: 342 guides, 15572 points; base 21546, outer 6840, fuzz 1358, temple 3180
(total 32924 curves); six views 768 px 16 spp pass28.
[PASS-29] D-11 crown-cover test: new layer cm_hair_crown in run_copies (az_keep ((-30,30),),
k 24, seed 97, sub_clumps 1, spread 0.9, wave 0, length_var 0, radius 0.00014->0.00003,
576 curves) added on pass 24 state (swirl 24/-14, outer wave 0). Result NEGATIVE: top still
two long pale troughs flanking the central crossed locks (one irregular interrupted central
part zone); front crown gained an added row of short spiky/looped tufts from the cover layer;
sides tight flat slabs with sideburn strips; left/back unchanged (helmet crown, S sideburn
slab, oversized bun, exposed orange ears/behind-ear, nape single stray). Gates: penetration 0;
coverage 82 holes above8=0. Reverted crown layer. D-11 PARKED after six negative passes
(PASS-24..29) and two closed families (rope count; swirl/guide count; crown cover): it needs
a different vertex topology plan, not more scalars. Per [V3-24.2] log family under L and move
to the next open annotated defect D-13 (sideburn slab/temple slab), returning to D-11 with a
redesigned vertex strategy.
Numbers pass29: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1344, temple 3480,
crown 576 (total 32458 curves); six views 768 px 16 spp pass29.
[PASS-30] D-13 test: tendril guide thinned in make_hair_clumps (rv 0.35 -> 0.08 radius_mid,
off 0.003+0.004 -> 0.002+0.002). Result NEGATIVE: left profile still shows broad dark S
ribbon slab on cheek; front still slab sideburns. Isolation renders (left view, 768 px 16
spp): with cm_hair_temple hidden the slab PERSISTS; with cm_children_py (base) hidden the
slab DISAPPEARS (bare cheek, only faint wisp). So the slab is produced by BASE copies, not
temple. Cause found by reading make_hair_copies: per-copy waviness wavamp = uniform(0.003,
0.009) m is added along N for EVERY guide regardless of guide radius; on the 18-point tendril
guide 63 copies each wiggle 3-9 mm -> ~15 mm wide ribbon. Gates: penetration 0; coverage 82
above8=0. Next: scale waviness to guide radius.
Numbers pass30: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1344, temple 3480
(total 31882 curves); six views 768 px 16 spp pass30; iso renders iso_notemple_p30,
iso_nobase_p30 saved.
[PASS-31] D-13 fix: in make_hair_copies per-copy waviness changed from fixed uniform(0.003,
0.009) m to uniform(0.5, 1.5) * min(mean guide radius, 0.006) m. Normal guides (6 mm) keep
the same 3-9 mm waviness range; thin guides (tendril 0.48 mm) now wave 0.24-0.72 mm. Result
POSITIVE (partial): left profile sideburn is no longer the heavy dark slab; it is reduced to
a curved dark ribbon strand, still heavier/solid than the reference delicate wisp; front
still shows dark sideburn pieces (temple layer duplicates the tendril guide); crown/back/top
unchanged (D-11 two troughs, D-12 spikes, D-14 bare behind-ear/nape, D-15 bun). Gates:
penetration 0; coverage 82 above8=0. Kept the waviness change; reverted nothing. Next: remove
tendril root band from temple layer az_keep (55..92 -> 70..92) so the tendril is only in base.
Numbers pass31: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1344, temple 3480
(total 31882 curves); six views 768 px 16 spp pass31.
[PASS-32] D-13: temple layer az_keep narrowed 55..92 -> 70..92 (both signs) so the tendril guide
(root az ~64) is copied only by the base layer; temple curves drop 3480 -> 2100 (guides
70->42). Result POSITIVE (profile): left profile sideburn now reads as a reduced ribbon: a
small residual tuft above the ear plus one isolated S-curved thin tendril on the temple/cheek,
no longer the heavy slab; vision notes it is still stiffer/heavier than the reference feathery
wisp and lacks hair-fine quality. Front still shows solid dark slab-like strips at the temple/
cheek (front-fan temple guides az 72-80 at el ~31 plus base copies); crown seam, high hard
hairline, spikes unchanged. Back/top unchanged (D-11 two troughs, D-12 spikes, D-14 bare
behind-ear/nape, D-15 bun). Gates: penetration 0; coverage 82 holes above8=0. Kept the az_keep
narrowing. Next D-13 step: thin the temple-front fan guides (az 72-80) in base or cut their
copy band, judged on front + left profile.
Numbers pass32: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1344, temple 2100
(total 30502 curves); six views 768 px 16 spp pass32.
[PASS-33] D-13 test: front-fan temple guides |th|>70 given radius x0.35 in make_hair_clumps
(same thinning rule as the tendril guide). Result NEGATIVE: front still reads thick abrupt
dark slab-like strips at both temple/cheek; left profile vision reports a heavy S ribbon on
cheek and another thick hooked loop behind the ear/nape (no better than pass 32); crown/hairline
unchanged. Gates: penetration 0; coverage 82 above8=0. Reverted the x0.35 thinning; state is
pass 32 + temple az_keep 70-92. Next D-13 lever: temple-root guides (az 68/73/78 el 22/18/15)
in make_hair_clumps are full-radius (6 mm) and root in front of the ear; thin/raise those or
shorten their arcs, judged front + left profile.
Numbers pass33: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1344, temple 2100
(total 30502 curves); six views 768 px 16 spp pass33.
[PASS-34] D-13 test: temple-root guides (az 68/73/78) raised el +6 (to 28/24/21) and radius
x0.35 in make_hair_clumps. Result NEGATIVE: front still reads dark opaque flat slabs/ribbons
at both temples/cheeks (not thin wisps); left profile reads reduced S ribbon but too thick and
detached, oversized spiky bun, thick hooked nape lock (same as pass 32); gates penetration 0,
coverage 85 above8=0. Reverted both (roots back to el 22/18/15 full radius). Conclusion: the
front dark strips are the tendril guide copied 63x by the base layer, not the temple-root
guides. Next: add az_exclude to make_hair_copies; base excludes tendril band (59-69 both
signs); new thin layer cm_hair_wisp (az_keep 59-69, k 8, spread 0.6, wave 0.002, length_var
0.4) renders the single wisp.
Numbers pass34: 326 guides, 14804 points; base 20538, outer 6520, fuzz 1344, temple 2100
(total 30502 curves); six views 768 px 16 spp pass34.
[PASS-35] D-13: az_exclude param added to make_hair_copies; base excludes tendril band (59-69);
new layer cm_hair_wisp (az_keep 59-69, k 8, spread 0.6, wave 0.002, length_var 0.4) renders the
wisp. Result: front still shows dark vertical temple/cheek strips; left ribbon slightly reduced;
top unchanged. Numbers: 326 guides; base 18585, outer 6520, fuzz 1344, temple 2100, wisp 248,
total 28797; pen 0; cov 82 above8=0. Isolation renders (wisp hidden; then wisp+one layer hidden
each) still show the S lock in left profile -> strips are NOT wisp (nor a single layer; all four
layers hide tests kept the lock; see note). [PASS-35 NOT reverted; PASS-36 adds outer exclude.]
[PASS-36] outer layer also az_exclude 59-69: outer 6520 -> 5840 (17 guides fewer); base 18585,
fuzz 1344, temple 2100, wisp 248, total 28117. Front a second vision read still reports the dark
temple strips; isolation renders show the S lock persists with wisp hidden, and also with each
single layer hidden in turn (base, outer, fuzz, temple) -> the lock is drawn by more than one
layer or the hide call missed prefix matching; unresolved. OWNER STOP ORDER issued here.
[CORR-01] 2026-12-30 OWNER STOP ORDER (verbatim gist): stop the hair pass loop. Hair almost
fixed; missing hair patch in front of the ears (a patch that was never made); top of head still
reads bald -> originate strands from the middle of the temple to fill those places with guide
hairs. Face is getting worse day by day and more masculine; stop. Use Google GNM and its models;
let GNM do the fitting first; when it fully fits, bring the model inside Blender and show the
owner; then use that fitted GNM model over our model to fit the face. ALL hair work is PAUSED
until the GNM face path is done and shown. Do not run anotheroptional hair pass, do not use
CharMorph face sliders to approximate the identity again (that is what deformed the face).
OPEN HAIR ITEMS RECORDED FOR LATER (do not lose): i) front-of-ear hair patch absent (both sides);
ii) top/crown still reads bald; iii) add temple-origin guide strands to fill top + front-of-ear;
iv) source of the persistent S cheek lock still unisolated by layer-hide test.
GNM FACE PATH STARTED: cloned google/gnm; gnm env at gnm-research/env; gnm_head.npz v4.0
downloaded (53.8 MB); model loads 17821 verts, 253 identity, 383 expression, 4 joints;
front landmark map built via MediaPipe 468; identity fit to P39 panel 1: weighted RMS 1.53 px
(ref IOD 111.48 px), coefficients saved gnm-research/weights/gnm_fit_report.json; render montage
weights/gnm_fit_montage.png. Vision: 2D landmarks align well but clay shape still reads longer,
heavier, more masculine than the reference (needs depth/profile constraint, expression and
shape review before it is shown in Blender).

[V3-14] CODE AND SCENE REFERENCE (CURRENT)
[CODE-ENV] Repo /home/riju279/Documents/code/CharMorph branch agent-mcp-upstream.
Sandbox /home/riju279/.hermes/cache/scratch/charmorph_agent_test. Renders out/fit2/, new
comparisons out/compare/. Python: never bare python3; sandbox .venv for bcall; uv run --with
for image tools. GPU law: no in-process GPU; one GPU user at a time; CPU Cycles for renders.
[CODE-HAIR-CLUMPS] make_hair_clumps(): builds guide curves cm_clumps and cm_clumps_guides:
front fan arcs (n_front 40, a0_front 40 at present), great-circle arc() with part swirl for
|az|<30 (amp 24 deg; centre pair |az|<4 uses -14 deg), ear region, crown meridians, bridge
guides (roots el 12-13), crescent fillers, temple transition, temple roots el 15-22 (3 per
side az 68/73/78), low-band behind ear el 6, back fan, bun with coiled clumps and 10-clump
spiral plug (bun_radius 0.034 m, plug radius bun_radius*0.42*(1-0.45t), yoff 0.004+bun_radius*
0.90t, 14 pts each, rr 0.014), per-clump radii. lift 0.0045 * lf * sin(pi t)^0.9 applied only
front/top. Defaults radius_mid 0.006, root 0.004, tie 0.006, steps 44, seed 7.
[CODE-HAIR-COPIES] make_hair_copies(): copies guides to thin curves, numpy, layers:
sub_clumps grouping (each guide's copies split into N ropes with own centreline), twist_deg,
root_hug, wave_spine and wave_cycles along spine, keep_every guide subsampling, length_var
per-strand length scaling from root, az_keep root azimuth whitelist (deg, list of ranges,
both signs), min_clear clamp via BVH nearest from evaluated depsgraph with radial outward
direction from centroid of all copy points (pass 14), radius_root/tip. Signature at present:
(k_per_guide=600, seed=11, name="cm_children_py", guide_name="cm_clumps_guides",
radius_root=0.00015, radius_tip=0.00005, spread=1.6, twist_deg=60.0, root_hug=0.0,
wave_spine=0.0, wave_cycles=1.6, keep_every=1, length_var=0.0, sub_clumps=0, az_keep=None,
min_clear=0.0022).
[CODE-HAIR-MAT] hair_pbr_material(targets, name="cm_hair_pbr", ...) Principled Hair BSDF
HUANG/MELANIN. Locked values: melanin 1.0, redness 0.10, roughness 0.62, radial 0.65,
coat 0.0, rand_c 0.05, rand_r 0.10, ior 1.45, aspect 0.85. Never revert to melanin 0.82-0.96
with coat 0.15 (grey/golden highlight). Do not change world/lights to fix hair colour.
[CODE-PROBES] hair_coverage_probe(guide_name, bin_deg=5.0, az_range=(40,150),
el_range=(-10,60), max_gap=0.008); hair_penetration_probe(step=8, objects=None, depth=0.0015)
radial-centroid version; ray_grid_probe; guide_points_probe; skin_audit; hide_objects(prefixes,
hide); hair_areal_coverage; hair_white_test; hair_debug_guides.
[CODE-RENDER] render_portrait(path, size, res, samples, engine, yaw_deg) old beauty rig:
Cycles CPU head crop size 0.24 res 768 samples 32 yaw 0/90/180 + ear crop 0.20 1024. Lighting
locked: cm_key 46 W at (-1.45,-0.95,0.20) size 0.90 warm (1,0.96,0.92); cm_fill 22 W at
(1.15,-0.85,0.00) size 1.40 cool (0.90,0.94,1.0); cm_rim 40 W at (0.50,1.10,0.60) size 0.60;
cm_bounce 16 W at (0,-1.35,-0.22) size 1.3 warm (1,0.95,0.90); world cm_studio_world grey
0.38 strength 0.45. cm_bounce fixed the dual-tone face/neck shadow fault. New comparison
renders need the neutral reference-like rig per PROC-01.2 and must not silently reuse the
beauty rig numbers as reference camera.
[CODE-LOOK] looks/bengali_woman_clean.json: 8 body controls (waist, hips, glute, chest,
thigh, stomach, butt, female); face controls reset to defaults. apply_look pops hair key.
[CODE-SCENE] Character Vitruvian female 162 cm; mesh cm_vitruvian 173,928 verts; skin material
UDIM.Skin groups VitruvianSkin, CharMorphSettings; colour attributes are CharMorph masks
(MicroNormals, TeethMask, Tension_AreaMask, BeardShadowMask, HairAO, SkinDensity, ColLipMask);
zero vertex groups; two particle modifiers brows/lashes; skin verified clean [L-09].
[CODE-RUN-COPY] run_copies.py current layers after pass 22:
 base cm_children_py: k 63, sub_clumps 7, spread 0.75, radius 0.00018->0.00003, wave_spine
 0.004, length_var 0.12;
 outer cm_hair_outer: k 40, keep_every 2, sub_clumps 4, spread 0.55, wave_spine 0.003 cycles
 1.5, length_var 0.20;
 fuzz cm_hair_fuzz: k 14, az_keep ((0,60),(-60,0)), spread 0.9, wave 0.006, length_var 0.80,
 radius 0.00009->0.00002;
 temple cm_hair_temple: k 30, az_keep ((55,92),(-92,-55)), sub_clumps 4, spread 0.45,
 wave 0.004 cycles 1.4, length_var 0.35, radius 0.00022->0.00003;
 all assigned cm_hair_pbr; guide set 326 clumps / 14,804 guide points; last counts base
 20,538 + outer 6,520 + fuzz 2,548 + temple 3,360 = 32,966 curves.
[CODE-FACE-FIT] /home/riju279/.hermes/cache/scratch/gnm-research/face/: face_landmarker.task,
landmark_bary.json, fit_face2.py, fit_face2.log, final_controls.json. Known: re-applying 58
controls mechanically works but render mismatch (tall cranium, big ears, wide flat nose, thin
lips, weak chin): CharMorph parametrization cannot reach identity; need GNM geometry in scene.
[CODE-SHOWN-BLEND] Saved scene for owner inspection: out/charmorph_hair_pass22.blend, 342 MB,
packed textures (16 packed, 0 unpacked of 18 images). The flatpak Blender window on it is his;
never edit that file while the window holds it.

[V3-15] CHECKLISTS
[CHK-VIEWS] Every hair pass renders and inspects SIX views: front, left profile, right
profile, back, three-quarter, top. Every view gets either a montage verdict or "not judged"
with reason; top judged by rule [G-05]/[H-15].
[CHK-FULLLOOK] Face judgement only with skin, brows, dark-brown iris applied; no bald or
browless face render is evidence; check full look montage against P39 panel 1.
[CHK-LOCK] Stage lock requires: every gate of the stage passed with numbers; montage per view
vision pass; owner has seen the state (attached files or live Blender) and did not object;
report states files and the acknowledgement.
[CHK-FRESH] Fresh session: read V3 fully -> open P38/P39/P41 with vision -> check Desktop
annotations -> git log/status -> bridge check/sync -> bare head isolation -> baseline
montages -> start next defect.
[CHK-ANNOTATION] Before each pass: ls -lat ~/Desktop; open any new screenshot; list its cyan
marks; map each mark to a fact and defect; include in report what was addressed and what
remains.
[CHK-REPORT] Report contains the six blocks of V3-05; every claim backed by a montage path or a
number; MEDIA attachments for montages; no hedge words.
[CHK-COMMIT] Commit message names pass number, stage, defect ID and one structural change;
push to origin agent-mcp-upstream; copy agent_api to sandbox if changed; restart bridge.
[CHK-SHOW] Show only when the owner asks; pack textures; open via flatpak with display env;
report path and what is in the scene; do not promise bridge control of that window unless its
bridge exists.
[CHK-TOOL] No bare python3; no raw blender -b for project work (use agent_api/bpy bridge);
one GPU user at a time; no new .blend files where JSON look/config fits (the shown blend is a
deliberate snapshot only).

[V3-16] FORBIDDEN SHORTCUTS (REPEAT OF IMPORTANT BANS)
[V3-16.1] No parameter sweeps on a structure whose cause you have not named.
[V3-16.2] No random scatter layers standing in for designed guides.
[V3-16.3] No face control stacking from zero (L-10).
[V3-16.4] No stage lock from a number alone; no lock without a montage.
[V3-16.5] No bare body renders to owner; no wet reference as target.
[V3-16.6] No claims not backed by tool output, render and vision read.
[V3-16.7] No one-off scripts where the driver and agent_api fit.
[V3-16.8] No judging from a camera that does not match the reference view.
[V3-16.9] No work on clothing before stage 2 locked; no body edit before stage 3.
[V3-16.10] No editing a .blend that a live GUI window holds; no rebuilding under a name an
open window holds.
[V3-16.11] No invented render numbers; if a tool fails, say so.

[V3-17] FIRST ACTION AFTER THIS FILE IS ACCEPTED AS THE GOAL
[V3-17.1] Read V3 by grep, open P38, P39, P41 with vision, list Desktop annotations again
(confirm they are the four files ANN-01 to ANN-04 or newer).
[V3-17.2] Build the comparison pipeline (PROC-01 to PROC-05, PROC-08) and record baseline
numbers on the current pass-22 state: front vs P39 panel 1, left profile vs P41 profile panel,
right profile, back vs P41 back panel, top channels count, bun ratio, skin Lab patches, face
landmarks. Save all sidecars and baseline report under out/compare/numbers/BASELINE.md.
[V3-17.3] Fix in this order: D-11 crown top channels (structural rope/guide change, verify on
top + front montage), D-13 sideburn slab and heavy second lock (remove slab, single thin wisp
if kept), D-14 behind-ear cover and nape tidy (behind-ear roots az >=104 el 2-8; low nape band
plus few short placed wisps), D-12 crown outline spikes, D-15 bun compact sizing per measured
ratio. Each pass: one structural change, six views, montage, numbers, commit, report.
[V3-17.4] Do not start stage 2 until stage 1 stage-lock gate [G-12] is met and the owner has
seen the final hair state. Log visible face/skin defects (nose bulbous, pebbly red skin, pale
iris, slab brows) as carried-forward items D-21..D-26 in every hair report until fixed.
[V3-17.5] If the owner gives a new correction mid-pass, apply it first, update the ledger with
a new L entry if it reveals a new failure mode, and continue.
[V3-18] APPENDIX A: THE FOUR FAILURE THEMES IN DEPTH (WHY TIME WAS LOST)
[V3-18.1] Theme 1: The comparison target was wrong, so the loop could not converge.
  For most of the hair stage the target in the agent's head was a prose summary (V1 4.3) written
  from a wet-page profile, plus a handful of renders (front, profile, back) at the beauty rig.
  Because the actual dry sheets were never opened panel by panel during the work, several
  beliefs were simply false: that the dry woman has a medium-large bun; that a confident
  tendril exists; that the crown can be judged from a front render; that the skin is a uniform
  smooth brown; that the nose is a "Greek" failure only. When the owner finally annotated the
  live file, the marks matched the real pages, not the summary. The loop ended only when the
  pages were opened. Permanent rule: every judgement starts with the page open on disk; the
  montage puts the page crop beside the render; the report cites the fact ID.
[V3-18.2] Theme 2: Partial view checks and local fixes on a coupled system.
  Hair is one surface with six views. Each structural change moves the defect around: the
  centre part experiments moved the gap from the hairline to the apex and back; raising temple
  roots to kill an ear-level shelf uncovered the mastoid; narrowing the fuzz band killed the
  crown halo and then left the hairline stiff; lowering length variation calmed the crown and
  then made ends gather at the bun leaving the top with channels visible only from above. A
  per-pass invariant checklist (part count, channel count, crown smoothness, temple slab
  count, wisp count, behind-ear cover, nape tidiness, bun ratio, coverage, penetration) applied
  to ALL six views would have shown each oscillation immediately. The ledger rule [L-06] is
  therefore not optional: fix one defect, then re-run all invariants before calling it fixed.
[V3-18.3] Theme 3: Measuring the wrong thing (proxy gates).
  Landmark RMS 1.6 px on a 2D front view passed while the 3D head was wrong. Coverage probe
  zero holes passed while the top view showed seven channels. Penetration 261 points persisted
  through parameter changes because the gate formula was broken on flipped normals. Two
  lessons: (a) a gate must be shown to fail on a known bad case before it can be trusted; (b)
  a gate measures only what it encodes: coverage does not encode smoothness, IoU does not
  encode texture, DeltaE does not encode pore scale. The union of gates plus the vision read
  on the montage is the smallest honest test.
[V3-18.4] Theme 4: Process friction mistaken for progress.
  Restarting the bridge every bridge change is necessary; but running the full 5-layer build
  with 3 renders for a scalar test costs minutes and hides which layer moved; meanwhile a
  structural test that only needed one layer was not isolated. Also 209k-point probes took
  time while a single isolation render of one layer near the defect would have named the
  source. Rule: isolate the offending layer or guide first (hide_objects or a small probe
  around the defect coordinates), design the minimal test, and only then rebuild everything.
  Never write a new script for a test that an existing parameter covers.

[V3-19] APPENDIX B: TERMINOLOGY (GREP GLOSSARY)
[TERM-01] Crown: the top-and-back surface of the head between hairline and vertex/occiput. In
our renders "top" view means looking down the +Z axis at the crown. Reference pages show it
only from front, sides and back.
[TERM-02] Vertex: highest point region of the skull; in the hair flow the strands sweep up
from the hairline and over the vertex toward the bun.
[TERM-03] Part: the narrow line where hair divides; dry reference: single narrow pale line,
central or barely off-centre at the front hairline, continuing back as a narrow pale line.
[TERM-04] Channel / trough: an unintended long light gap between locks exposing lighter
under-layer or scalp; owner annotated seven of them from the top ([ANN-02]); target count is
one (the part line) and shallow.
[TERM-05] Sub-clump: grouping of copies around one guide into N ropes, each rope with its own
centreline; gives rope-like locks; too many ropes over the crown opens channels (D-11a).
[TERM-06] Slab: a thick flat dark lock reading like a pasted strip (the sideburn slab and the
second heavy cheek lock are slabs; the brows were slabs).
[TERM-07] Wisp: a single fine group of strands, thin at root and tip, allowed at most one per
side on the cheek ([H-05]).
[TERM-08] Slab vs wisp width test: wisp group width at cheek <= 0.06 IPD; slab reads far wider
and solid; see [G-15].
[TERM-09] Mastoid: the bone bump behind the ear; "behind-ear cover" means hair covers the
scalp at and around the mastoid up to the nape hairline; owner marked bare skin there.
[TERM-10] Nape: back of neck under the bun; reference: tidy soft hairline, a few short curly
flyaway strands; our failure: sparse clumped loops on bare neck.
[TERM-11] Occiput: back of head; bun sits low at lower occiput / upper nape.
[TERM-12] Bun: coiled chignon, low, compact, small-to-medium, centred, softly coiled; "plug"
in code is the 10-clump spiral filling the bun centre.
[TERM-13] IPD: inter-pupillary distance; used as a scale normaliser for wisp width and other
facial ratios.
[TERM-14] IoU: intersection over union of binary masks after scale alignment; silhouette gate.
[TERM-15] DeltaE2000: perceptual colour difference in CIELAB; gate on cheek, neck, arm, foot.
[TERM-16] RMS: root-mean-square of landmark offsets after Procrustes similarity alignment in
pixels at a fixed head pixel height; gate [G-09].
[TERM-17] Montage: the side-by-side evidence image (reference crop left, our render right,
same head height, label) under out/compare/montage/.
[TERM-18] Sidecar: JSON file next to every crop and montage storing source path, crop box,
camera, numbers, verdict.
[TERM-19] Pallu: the free end of the sari draped over the left shoulder down the back.
[TERM-20] Bindi: small round maroon dot centred between the brows (P39 shows it).
[TERM-21] Jhumka: bell-shaped dangling earrings; silver here; both ears (P39, P38, P41).
[TERM-22] Beauty rig: the locked portrait lighting set (cm_key/cm_fill/cm_rim/cm_bounce/
cm_studio_world); for beauty and regression only, never the reference-camera evidence rig.
[TERM-23] Neutral comparison rig: the flat-gray studio setup in PROC-01.2 used for reference
montages and tone measurements.
[TERM-24] Dry pages: pg-038, pg-039, pg-041. Wet pages: pg-040, pg-042 to pg-045 (forbidden).

[V3-20] APPENDIX C: REFERENCE MEASUREMENT WORKSHEET (FILL BEFORE FIRST FIX PASS)
[V3-20.1] Before changing hair, measure and write here (append values; do not guess):
  M-01 P39 panel 1 crop box, image size.
  M-02 P39 panel 1: head height px (hair top to chin), head width px (widest incl ears), IPD px,
     part line width px and its x offset from head midline; hairline height at midline and at
     left/right temple; brow thickness px; eye opening height px; lip height px; lip width px;
     nose width px; head height / face ratios.
  M-03 P39 all panels: cheek patch box and median Lab; neck patch box and median Lab; nose-tip
     redness patch; under-eye patch; forehead patch; per panel medians and spread.
  M-04 P41 left profile panel: crop box; head height px; hair silhouette lift above skull at
     front, vertex, occiput (px); ear height; bun depth behind occiput px, bun vertical centre
     relative to ear top and ear lobe; chin projection vs lip line; nose tip projection vs
     chin and nasal root; bridge curvature sign (straight/slight convex).
  M-05 P41 right profile: same as M-04 (both profiles consistent per F-08).
  M-06 P41 back panel: crop box; head width at ear level px; bun width px, bun height px,
     ratio r_bun; distance from bun bottom to neck line; nape hairline shape notes.
  M-07 P38 (both profiles, back, front): repeat M-04 to M-06 as cross-check; record whether
     P38 and P41 agree on tendril (they do not; log the conflict).
  M-08 P38/P41 front panels: total height px (head top to feet); head height px; shoulder
     width; waist; hip width; ratios to head height for stage 3.
  M-09 P38/P41 clothing: sari border width as fraction of body width; pallu width; blouse
     neckline depth front vs back; sleeve ending length; bangle location.
  M-10 Store all numbers in out/compare/numbers/reference_measurements.json and echo key ratios
     here; every later gate uses these numbers, not memory.
[V3-20.2] Gate adaptation rule: the default thresholds in V3 section G are starting targets
(for example IoU 0.92, DeltaE 5/10, bun 10 percent, RMS 1.5 px). Once M-01 to M-10 exist, the
agent may propose tighter or looser thresholds with a reason written next to them; the owner's
approval or a measured justification is required; otherwise defaults stand.

[V3-21] APPENDIX D: DETAILED STAGE 2 FACE/SKIN METHODS (FOR WHEN STAGE 1 LOCKS)
[V3-21.1] Environment prep: read all files in /home/riju279/.hermes/cache/scratch/gnm-research/
face/; run fit_face2.py --help or read its top docstring to remember the pipeline; open
final_controls.json and fit_face2.log; do not re-derive from zero. Recover the pre-crash
realistic-face recipe from session history (session_search) before inventing anything. The
notes say the realistic GNM-based face fit existed before the GPU crash and was lost; the
slider re-application produced wrong identity. Plan the comparison baseline first: render the
current full look at matched front camera and profile camera and build montages against P39
panel 1 and P41 profile; record the mismatch list in exact terms (cranium width, ear size,
nose base, lip thickness, chin projection).
[V3-21.2] Option A: replace CharMorph head geometry with the GNM fitted head mesh.
  Steps: export/obtain GNM head mesh with the fitted shape; align to CharMorph head frame
  (scale/rotation/translation so eye line, ear canal, neck seam match); cut CharMorph head at
  the neck seam and bridge or blend to GNM neck at the same vertex ring; rebuild UDIM skin
  mapping on the new head (transfer via nearest-surface barycentric from old head, or remap
  UV); transfer colour attributes (masks) by nearest-surface; check shading normals; run
  skin_audit; render full look. Risks: UV mismatch, mask transfer artefacts, neck seam; gates:
  visual seam check + full-look montage + landmark RMS + tone DeltaE.
[V3-21.3] Option B: transfer the GNM fit displacement to the CharMorph head vertices.
  Steps: map each CharMorph head vertex to GNM surface (nearest triangle barycentric); compute
  displacement from GNM neutral to GNM fitted shape at that point; apply as shape key /
  corrective smooth with falloff to protect neck; iterate with landmark fit; render montage.
  Risks: topology difference (GNM higher/different), local fold; gates: rim/nose/lips/eyes
  vision, landmark RMS, no spike normals.
[V3-21.4] Option C: hybrid: keep CharMorph head but add a lattice/mesh-deform driven by the
  GNM landmarks; lower risk but weaker identity; only if A and B blocked by time; must be
  reported as hybrid.
[V3-21.5] Brows: inspect current brow asset setup (mind_eyebrows_14 particle hair? asset cards?)
  and replace with strand/fine card system: natural arch, moderate thickness, dark brown-black;
  no slabs; check against P39 brow line in the front montage; measure brow thickness/eye
  opening ratio; if the asset library only has slabs, build a curve-based brow or displace the
  asset; document chosen path.
[V3-21.6] Eyes: find eye material/shader for iris colour; set dark brown; check cornea
  highlight subtle not staring; sclera not too white; lower lid coverage; compare P39.
[V3-21.7] Skin tone and texture: current skin uses UDIM.Skin; find albedo/roughness/normal
  maps; adjust tone to golden-olive medium-deep brown via material colour or map; reduce normal
  strength / pore size; reduce redness mask strength if present; verify CM bounce light keeps
  neck same family; use PROC-05 Lab patches and 100 percent crop comparison; note that skin
  colour may need separate lighting fairness check because the locked beauty rig is warmer
  than the reference page's neutral studio; tone gate uses the neutral comparison rig.
[V3-21.8] Accessories on face: bindi small maroon disc or texture plane on forehead between
  brows; silver jhumka earrings from a model or built geometry with metallic material;
  subsurface not needed; verify in P39 matched closeup montage; if deferred to stage 4 say so.
[V3-21.9] Iterate: each face pass changes ONE thing (geometry option, brow, iris, tone,
  texture), commits, builds montages and numbers; no stage lock until all face gates.

[V3-22] APPENDIX E: DETAILED STAGE 3 AND 4 METHODS (FOR LATER)
[V3-22.1] Stage 3 body: after stage 2 lock, build full-body matched renders front, left
profile, right profile, back on the neutral rig at same framing as P38/P41 panels; desaturate
or use silhouette masks; compute height, shoulder, waist, hip, leg proportions ratios (PROC-07)
and IoU; compare skin Lab on arms and feet; make only measured adjustments; each adjustment
its own pass; remember the 162 cm current height is a scene value not a reference fact: derive
target height from reference panel ratios and report; do not show body renders before stage 3
and only as internal comparison montages.
[V3-22.2] Stage 4 sari: this is a draping and cloth problem; likely need cloth simulation or
manual mesh drape. Approach choices to evaluate: (a) polygon cloth simulation (Blender cloth)
over the fitted body with pinned pallu over left shoulder and pleats at waist; (b) parametric
sari mesh generated by curve sweep; (c) hybrid sculpt plus cloth. Reference study must
measure border width, pallu width and fall, pleat count at front waist, hem height, blouse
cut; colors sampled from P38/P41 (dry). Fabric material: soft sheen cloth, sheen low, not
glossy, no wet look. The wet page draws must not be used. Accessories: bindi, earrings, bangle,
bare feet. Gates: montages at all four views, silhouette IoU, vision (drape reads as sari with
border and pallu over left shoulder).
[V3-22.3] Future research note (not now): the owner earlier pointed to cloth simulation
research and a cloth sim project (openfashion ac9 cloth sim changelog) for Indian clothing
difficulty; record for stage 4 literature study. Do not start research or code for it before
stage 2 lock; include in the stage 4 plan.

[V3-23] APPENDIX F: SELF-TEST BEFORE ANY PASS (ANSWER IN THE PASS REPORT)
[V3-23.1] Q1 Which reference page and panel am I matching, absolute path, and when did I last
open it with vision? (must be this pass)
[V3-23.2] Q2 Which fact IDs from section V3-08 does this pass touch? Quote them.
[V3-23.3] Q3 Which owner annotation (ANN-01..04 or newer) does it address, and which mark?
[V3-23.4] Q4 What is the one structural change, and what is the named cause (with isolation
evidence, not analogy)?
[V3-23.5] Q5 Which six views will be rendered and how is the camera matched per view
(yaw/pitch/lens/distance/head-height fraction)?
[V3-23.6] Q6 Which gates will be reported, with last pass numbers and target numbers?
[V3-23.7] Q7 Which previous pass attempt does this resemble ([PASS-nn], [L-nn]) and why is it
not a repeat?
[V3-23.8] Q8 What would failure look like, and which gate would catch it?
[V3-23.9] Q9 What will NOT be changed (face, body, clothing, material locks)?
[V3-23.10] Q10 In one sentence, what does the owner see if this works, compared to which
reference crop?
[V3-23.11] A pass without these ten answers is not started. The answers are pasted at the top
of the pass report in shortened form.

[V3-24] APPENDIX G: LOOP GUARD PROTOCOL (WHEN THE SAME DEFECT RETURNS)
[V3-24.1] If a defect returns after having been marked fixed: STOP feature work. Open the
previous pass that fixed it and the pass that re-broke it. Name the coupling (what changed
that touched the first fix). Write a coupling line like "gap closed by crossover also raises
vertex strands, causing channels when swirl moves them". Then design a change that satisfies
both constraints simultaneously, verified on all views in one test render before rebuild.
[V3-24.2] If three passes in a row fail to move a measured defect by at least 20 percent,
the approach family is wrong: stop scalar changes, switch structure or method, and record the
abandoned family under L with reason. Examples already known: wide guides, dense parallel
guides, cover everywhere fuzz, sideburn guides, bridge at ear level.
[V3-24.3] If the same probe number refuses to change under parameter changes (like the 261
penetration points), freeze geometry work and audit the probe formula on a synthetic point
(one vertex known inside by 3 mm, one outside by 3 mm). Log formula fix as its own pass.
[V3-24.4] Keep a "do not try again" list appended here:
  N-01 37 wide guides (fused cap); N-02 105-233 dense parallel guides (towel); N-03 k 120
  (glued); N-04 8-16k thin copies without sub-clump (ribbons); N-05 waves 12-30 mm on thin
  copies (firefly/flicker); N-06 keep_every 2 without replacement (bare patches); N-07 root_hug
  0.35 (pressed cap); N-08 uniform lift 22 mm (helmet); N-09 random flyaway layer; N-10 centre
  crossover guides with vertical path (widow peak); N-11 bridge/low-band roots at ear level
  el 2-8 in FRONT of ear (ear shelf); N-12 raising roots without replacing behind-ear cover
  (bare mastoid); N-13 fuzz over whole scalp (crown halo).

[V3-25] APPENDIX H: REFERENCE PAGE CONFLICT LOG
[V3-25.1] Conflict K-01: pg-038 says no long face-framing lock; pg-041 profile says a thin
loose curved tendril in front of the ear on each side. Ruled: default one thin wisp per side;
zero thick lock; owner may rule "no tendril". Status: pending owner confirmation optional.
[V3-25.2] Conflict K-02: V1 summary said bun medium-large and tendril confident; actual pages
say compact small-to-medium and delicate wisp. Ruled: pages win. Status: resolved.
[V3-25.3] Conflict K-03: V1 hair flow read was sourced from pg-040 (wet page) profile. Ruled:
pg-040 is flow-study only, never a skin/finish/bun target. Status: resolved (REF-CROP-02..04
marked study only).
[V3-25.4] Conflict K-04: top view absent from all dry pages vs owner top annotation. Ruled:
[H-15], judge by one-part smooth-crown rule.
[V3-25.5] On any new conflict: add K-nn with the two statements, the ruling, status, and in
the next report mention it was encountered.

[V3-26] APPENDIX I: REFERENCE CROP COORDINATE PLACEHOLDERS (MEASURE, DO NOT TRUST)
[V3-26.1] P39 grid: three columns, two rows; page 1344x756. Panel 1 (top-left neutral front)
recorded earlier around offset +14+18 and cell 435x361; verify by opening the page and, if
different, correct this line with measured box.
[V3-26.2] P38 and P41 four panels: measure each panel box on the page, record in worksheet
M-07/M-08 with the sidecar json; never crop by guessed fractions from memory.
[V3-26.3] For crops upscaled for reading, keep both original-scale crop and upscaled copy;
comparisons use original-scale crop resized to common head height; record method.

[V3-27] APPENDIX J: WHAT "DONE" MEANS, FINAL CHECKLIST
[V3-27.1] Hair: six views match P38/P41/P39 by montage vision; top has one part only; no
slabs, no spikes, behind-ear covered, nape tidy, bun compact ratio pass; coverage 0 holes above
hairline; penetration 0; material locked; owner saw it.
[V3-27.2] Face/skin: full look matches P39 panel 1 by montage vision; profile matches P38/P41
nose line; GNM geometry in; brows natural; dark brown iris; tone gates pass; texture fine;
bindi and earrings present.
[V3-27.3] Body: turnarounds match P38/P41 proportions by measurements; skin tune consistent.
[V3-27.4] Clothing/accessories: sari, blouse, border, pallu left shoulder, bangle left wrist,
earrings, bindi, bare feet match P38/P41 in all four views; dry look only.
[V3-27.5] Final: every ANN mark from all Desktop screenshots is either solved or explicitly
signed off by the owner; every stage gate passed; all evidence files exist under
out/compare/ with sidecars; owner saw the final scene in his Blender and the montages.
[V3-27.6] Only then write "done". If any line of this section is unmet, say which in the
report and continue.

[V3-28] QUICK TAG INDEX (GREP CHEAT SHEET)
[V3-28.1] To find everything about hair facts: grep -n "\[H-" FILE
[V3-28.2] Face/skin facts: grep -n "\[F-" FILE
[V3-28.3] Body facts: grep -n "\[B-" FILE ; clothing: grep -n "\[C-" FILE ; accessories: \[A-
[V3-28.4] Reference pages: grep -n "\[REF-" FILE ; crops: \[REF-CROP ; annotations: \[ANN-
[V3-28.5] Gates: grep -n "\[G-" FILE ; procedures: grep -n "\[PROC-" FILE ; commands: \[CMD-
[V3-28.6] Defects: grep -n "\[D-" FILE ; stages: grep -n "\[STAGE-" FILE ; future: \[FUT-
[V3-28.7] Failure ledger: grep -n "\[L-" FILE ; pass history: grep -n "\[PASS-" FILE ;
code reference: grep -n "\[CODE-" FILE ; worksheets: grep -n "M-" FILE (in V3-20) ; self-test:
grep -n "Q" FILE within V3-23 ; conflicts: grep -n "K-" FILE ; do-not-repeat: grep -n "N-"
FILE (in V3-24).
[V3-28.8] Every block in this file begins with its tag in square brackets at column 1, so a
grep with -n and the tag pattern returns the line number to open with read_file offset.
[V3-29] APPENDIX K: PARAMETER SEMANTICS AND FAILURE MODES (HAIR CODE)
[V3-29.1] make_hair_clumps parameters (guide geometry):
  n_front: number of front fan guides across the forehead (a0_front span). Higher = denser
    cover; too high with wide radius fuses; too low leaves gaps at hairline. Current 40.
  a0_front: front root elevation in degrees (hairline height). Current 40. Lower puts roots at
    ear level in front (bad: curtain/sideburn roots); higher recedes hairline.
  n_strands: strands per clump guide thickness model; 6 default.
  radius_mid / radius_root / radius_tie: guide tube radii; guide centre sits about 0.85 of
    radius off the skin; smaller hugs scalp; current mid 0.006 m. Reducing side guides radius
    is a structural lever for flat sides (not yet fully used).
  steps_front / steps: arc sampling steps (44). More steps = finer path, slower.
  lift: front/top lift metres (currently 0.0045 * sin(pi t)^0.9); higher = helmet dome; zero =
    pressed cap. Applies only where lf active (front/top).
  bun_radius: bun coil radius (0.034 m currently, probably too large vs compact reference).
  n_side: side guide count; seed: randomisation seed; use_hairline_bins: hairline boundary
    bins from mesh measurement; tail_len: free tail extension.
  part swirl (inside arc()): for |az|<30 deg, amplitude 24 deg * sin(pi t) * (1-|az|/30) * sign;
    for centre pair |az|<4 amplitude -14 deg crossing the part above hairline. It fixed the
    radial spike fan and front cleft but may contribute to top channels; test isolation.
  root layout lists to know: bridge guides az 86/104/112/122/132 at el 12/12/13/13/12; temple
    roots az 68/73/78 el 22/18/15; low-band behind-ear az 112/118/124 el 6; crown meridians;
    back fan; ear region; bun coil and 10-clump spiral plug (radius 0.42 bun_radius (1-0.45t),
    yoff 0.004 + 0.90 bun_radius t, 14 pts, rr 0.014).
[V3-29.2] make_hair_copies parameters (strand geometry):
  k_per_guide: copies per guide. High with sub_clumps low = solid tubes; with sub_clumps high
    = ropes; current layers: base 63/outer 40/fuzz 14/temple 30.
  sub_clumps: ropes per guide. 7 base, 4 outer, 4 temple currently. Too many over crown opens
    channels (D-11a). Test 3 or 2 base with k raised to preserve total.
  spread: scatter of copies around guide centre as fraction of guide radius (times?). Base
    0.75, outer 0.55, temple 0.45, fuzz 0.9 currently. High = puffs/shelves; low = flat ribbon.
  twist_deg: rotation of copy offset around spine; default 60.
  root_hug: 0 fine; 0.35 pressed cap (do not use).
  wave_spine: metres amplitude along spine; 0.003-0.006 current; 12-30 mm historical causes
    hidden/flicker; 0 on crown test option.
  wave_cycles: cycles along spine (1.4 to 1.6 current).
  keep_every: guide subsample; keep_every 2 without replacement leaves bare patches (pass
    issue); if used, ensure other layers cover.
  length_var: fraction shorter from root; base 0.12 outer 0.20 fuzz 0.80 temple 0.35. High
    values cut tips mid-crown creating upright stub tips (pass 15 fix).
  az_keep: root azimuth whitelist degrees, tuple of ranges, sign separate. Used for fuzz
    ((0,60),(-60,0)) and temple ((55,92),(-92,-55)). Cannot exclude a single guide inside a
    range: for D-13 consider splitting a layer or adding an exclude parameter (documented).
  min_clear: metres clearance clamp; 0.0022 default current; uses BVH nearest and radial
    outward from copy-point centroid (pass 14). 0 disables. Clamp can move points; check
    silhouette after changes.
  radius_root / radius_tip: strand radii (base 0.00018->0.00003, outer 0.00025->0.00003,
    fuzz 0.00009->0.00002, temple 0.00022->0.00003).
[V3-29.3] Known layer purpose map (do not confuse roles):
  base cm_children_py: full-length main mass, ropes with sub-clumps, medium k.
  outer cm_hair_outer: every second guide, longer locks with wave, separated; can create
    silhouette spikes and shelves if spread/wave too high; contributes to top channels.
  fly cm_hair_fly: seed 37 style random flyaway layer (earlier configs); REMOVED from current
    run_copies layer list after pass 15/17? Verify in run_copies.py before relying. Rule L-03
    forbids random flyaway layer; placed wisps only.
  fuzz cm_hair_fuzz: short hairline fuzz, az limited to front hairline; keeps baby hairs.
  temple cm_hair_temple: side/temple transition band az 55-92; high k or spread produced
    puffs; currently 30, 0.45, 4.

[V3-30] APPENDIX L: EXACT VIEW RECIPES FOR EACH STAGE
[V3-30.1] Stage 1 hair comparison views:
  V-H1 front: reference crop P39 panel 1 (neutral front) and P38/P41 front head; camera yaw 0,
    pitch 0, lens 85 mm, head height fraction matched; neutral rig; look for hairline/part/
    silhouette/puffs/wisps/ear exposure.
  V-H2 left profile: reference crop P41 left profile head (and P38 profile as cross-check);
    camera yaw +90 (character's left side toward camera), pitch 0, lens 70-85 mm; look for
    crown line, forehead hairline, temple slab, ear, tendril wisp, bun position/size, nape.
  V-H3 right profile: same mirrored; both profiles must pass; P38 and P41 consistency.
  V-H4 back: reference crop P41 back head (and P38 back); yaw 180, pitch 0; look for crown
    smoothness, centre/path, bun size and centre, nape wisps, behind-ear coverage.
  V-H5 three-quarter: yaw about 35 deg, pitch slightly down like P39 downcast panels; used for
    behind-ear/mastoid cover and wisp read; reference crop from P39 three-quarter panel for
    hairline/front texture.
  V-H6 top: no reference image; render top view at matched head height on neutral background;
    count channels [G-TOP]; inspect part width [G-PART].
[V3-30.2] Stage 2 face views:
  V-F1 front closeup: reference P39 panel 1 crop; yaw 0, pitch 0, lens 85 mm, framing head only
    at matched head pixel height; full look; landmarks PROC-06; tone PROC-05; texture crop.
  V-F2 three-quarter downcast: reference P39 panel 3 or 6; match yaw and pitch by iris position;
    check lids, cheeks, nose shape from 3/4.
  V-F3 profile: reference P38 and P41 profile panels (head crop, full-body side views); lens
    chosen to match perspective; check nose bridge/tip, chin, jaw, neck.
  V-F4 side closeup at ear: check hairline/temple, earring, bindi, skin texture cheek/neck.
[V3-30.3] Stage 3 body views: V-B1 front, V-B2 left profile, V-B3 right profile, V-B4 back,
  full body matched to P38/P41 panels; head height ratio, body ratios, silhouette IoU, Lab
  patches on face/neck/arm/foot; compare all four.
[V3-30.4] Stage 4 clothing views: same four full-body views with sari, blouse, accessories;
  plus detail crops: border front, pallu back left shoulder, blouse back neckline, feet/bangle,
  earrings/bindi at face.
[V3-30.5] Stage 5 final: all of the above plus owner-signoff montages; no new views.

[V3-31] APPENDIX M: PASS LOOP TIMING, COSTS AND FAILURE COSTS
[V3-31.1] Typical costs observed (CPU build + renders): full 5-layer build about 14-19 s per
run plus render time 1-3 min per view at 768/32 spp; bridge start about 16-25 s plus add-on
load; probe step 8 over 4 layers about 1-2 min; earlier normal-sign penetration probe was
slower. Renders at 1024 for comparisons take longer; plan one comparison view per pass plus
quick 768 beauty views.
[V3-31.2] The cheap instrument order: (1) read reference page/crop; (2) measure with python
on existing png (no Blender needed); (3) use existing probe or a single-layer test render; (4)
only then full rebuild. Never start with full rebuild when a measurement or isolation test
can decide the question.
[V3-31.3] When a build is needed: change ONE layer or guide block; if you must change two for
a coupled constraint, state both and expect to judge both invariants. Keep the log line
grep-able: "pass N: <defect id> <what changed> counts=<...> gates=<coverage/pen/...>".
[V3-31.4] Record each pass in this file under PASS-nn with: change, numbers, gates, montage
paths, vision verdict, lesson. The history in V3-13 must stay current; append new passes
there so the next agent can grep.

[V3-32] APPENDIX N: WORKSPACE FILE MAP (ABSOLUTE PATHS)
[V3-32.1] Repo docs: /home/riju279/Documents/code/CharMorph/docs/
  GOAL_MASTER_PROMPT_2026-12-30_V3.md (this file)
  GOAL_MASTER_PROMPT_2026-12-30_V2.md (prior, still contains old API list)
  GOAL_MASTER_PROMPT_2026-12-30.md (V1 origins)
  locks/PROFILE_LOCK_2026-12-30.png (historical lock)
[V3-32.2] Repo code: /home/riju279/Documents/code/CharMorph/agent_api.py (master copy of add-on
  API, copied to sandbox scripts/addons/CharMorph/agent_api.py), looks/,
  scripts/addons/CharMorph/, docs/.
[V3-32.3] Sandbox: /home/riju279/.hermes/cache/scratch/charmorph_agent_test/
  bpy_bridge.py, bcall.py, run_copies.py, looks/, cfg/, scripts/, out/fit2/ (beauty renders:
  C4_front.png, C4_side.png, C4_back.png, C10_ear.png), out/compare/ (new evidence tree).
[V3-32.4] Reference extraction: /home/riju279/.hermes/cache/scratch/gnm-research/pdf/img/
  pg-000.png ... pg-045.png; concept.txt; study crops in ~/.hermes/cache/scratch/
  ref_p40_profile.png, ref_p40_profile_head.png, rp_big.png.
[V3-32.5] Face GNM work: /home/riju279/.hermes/cache/scratch/gnm-research/face/
  face_landmarker.task, landmark_bary.json, fit_face2.py, fit_face2.log, final_controls.json.
[V3-32.6] Owner Desktop annotations: /home/riju279/Desktop/charmorph_hair_pass22.png,
  charmorph_hair_pass.png, charmmorph_hair_pass2.png, charmmorph_hair_pass20.png (re-list).
[V3-32.7] Shown scene snapshot: /home/riju279/.hermes/cache/scratch/charmorph_agent_test/out/
  charmorph_hair_pass22.blend (owner's open window holds it; do not edit under him).

[V3-33] APPENDIX O: WHEN TO ASK THE OWNER AND HOW
[V3-33.1] Ask only when: (a) two reference pages conflict and the ruling in this file does not
decide; (b) a decision changes scope (accept a wisp or not; start stage 2 early; change body);
(c) a tool/credential wall stops progress; (d) he is being shown a state for stage lock.
[V3-33.2] Do not ask: to continue inside the goal; to re-explain marks readable from the
images; for permission to restart the bridge; to choose between obvious fixes the reference
decides.
[V3-33.3] Form of a question: one numbered line, state the two options, the evidence, the
recommended default, and stop. Never bundle multiple questions where one answer changes the
others.
[V3-33.4] When he corrects mid-pass: reply with one line acknowledging the correction in his
terms, apply it first, then report the pass. Never argue the summary back at him.

[V3-34] APPENDIX P: ADDENDUM LOG (APPEND ONLY)
[ADD-01] 2026-12-30 V3 created. Contains fact register from P38/P39/P41, annotation map
  ANN-01..04, gates G-01..G-20, procedures PROC-01..09, ledger L-01..L-22, pass history
  PASS-01..22, code reference.
[ADD-02] 2026-12-30 baseline compare pipeline built; PASS-23 (sub_clumps 3, k 147) rejected
  and reverted; evidence under out/compare/ (refcrops with sidecars, renders pass22/pass23,
  montage pass22/pass23, numbers baseline_* and pass23_*).
[ADD-03] 2026-12-30 PASS-24 outer wave 0 kept (top two troughs, no part lines); pass24
  renders/montages/numbers saved; next D-11e part swirl/crossover.
[ADD-04] 2026-12-30 PASS-25 swirl/crossover 0 test negative (five midline troughs, harsh centre
  gap); reverted swirl to 24/-14, outer wave 0 kept; root cause now assigned to guide coverage
  over the vertex; evidence out/compare pass25 renders/montages/numbers saved.
[ADD-05] 2026-12-30 PASS-26 (n_front 56) and PASS-27 (centre pair straight, -14 -> 0) both
  negative: top retains two flanking troughs; swirl/guide-count family closed per V3-24.2;
  reverted to pass 24 state; pass26/pass27 evidence saved; next: redesign vertex guide block
  without swirl (straight-back centre part with explicit crown fill).
[ADD-06] 2026-12-30 PASS-28 swirl-off dense straight fan negative (4 fore-aft top troughs, no
  part, spike fan); reverted to pass 24 state (swirl 24/-14, n_front 40, outer wave 0);
  pass28 evidence saved; next family: dedicated crown cover layer over |az|<30.
[ADD-07] 2026-12-30 PASS-29 crown cover layer (576 single-rope thin strands, az_keep |az|<30)
  negative: top two troughs unchanged, front crown gains loop/spiky tufts; reverted. D-11
  parked after 6 negative passes (24-29) with families: rope count, swirl/guide count,
  crown cover; evidence pass29 saved; next pass starts D-13 (sideburn slab/temple slab).
[ADD-08] 2026-12-30 PASS-30 tendril guide radius 0.35 -> 0.08 negative; isolation renders
  prove the cheek slab comes from base-layer copies with fixed 3-9 mm per-copy waviness.
[ADD-09] 2026-12-30 PASS-31 waviness scaled to min(mean guide radius, 0.006) positive partial:
  left profile slab reduced to ribbon strand; tendril still duplicated in temple layer
  (az_keep 55-92); next remove tendril band from temple layer.
[ADD-10] 2026-12-30 PASS-32 temple az_keep 70-92 positive partial: left profile has small
  tuft + one isolated thin S tendril (no heavy slab); front still shows solid dark temple/
  cheek strips from front-fan temple guides az 72-80; next thin that band.
[ADD-11] 2026-12-30 PASS-33 front-fan |az|>70 radius x0.35 negative: front strips remain,
  left profile reports heavy S ribbon again; reverted to pass-32 state; next: temple-root
  guides az 68/73/78 el 22/18/15.
[ADD-12] 2026-12-30 PASS-34 temple-root el+6 and x0.35 negative (front strips remain, left
  ribbon thick); reverted. Diagnosis: front strips = tendril guide copied 63x by base layer;
  PASS-35 adds az_exclude to make_hair_copies and a thin cm_hair_wisp layer.

[V3-35] FINAL INSTRUCTION
[V3-35.1] Start every turn inside the goal by choosing the next defect from the open stage in
[STAGE-1] (or the first open later stage), checking the Desktop, opening the reference page
and the annotation image, and running the pass with the six blocks of report [V3-05]. If any
doubt remains, grep this file's index [V3-02] and follow the row. Do not improvise a shortcut:
the shortcuts are all listed in the ledger with their cost.
[V3-35.2] End of V3.
