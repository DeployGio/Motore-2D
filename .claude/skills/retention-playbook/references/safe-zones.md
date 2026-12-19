# Safe zones and layout QC

Use with Part 7 of `SKILL.md`. Percentages are of frame width (W) and height (H). Platform UI moves a little between app versions — re-check against a fresh screenshot of the platform every few months.

## 9:16 (1080 × 1920)

| Zone | y-range | Content |
|---|---|---|
| Z0 platform top | 0–8.5% H | nothing (search bar, "Reels" header, camera) |
| Z1 HUD | 8.5–13% H | small brand mark / breadcrumb only (non-essential) |
| Z2 headline | 14–25% H | hook, title, sub-line, chapter titles — one block at a time |
| Z3 main content | 26–67% H | subject, face, photos, cards, labels, numbers, source tags. Visual centre ≈ 0.47 H; every box's bottom edge ≤ 0.67 H |
| Z4 captions | 69–76.5% H | subtitles only; baseline ≈ 0.73 H; two lines grow upward (max to 0.69 H) |
| Z5 platform bottom | 77–100% H, plus the right column x > 82–84% W below 0.44 H | nothing important — username, caption, audio and action buttons live here |

**Safe box:** x 0.14–0.86 W, y 0.15–0.765 H. Below 0.44 H, the right edge of anything important ≤ 0.82 W. Side margins: no text closer than 0.14 W to either edge.

### Rules
1. **Main subject in the centre** (centre 0.36–0.58 H). Characters' feet line ≈ 0.63 H so heads and faces land mid-frame. An empty centre with the subject at the bottom = FAIL.
2. **Captions under the content, never over it:** keep a 0.02 H gap between Z3 and Z4; while captions show, no card, number, sticker or figure in 0.67–0.765 H. Scale or move the content up — don't push captions up.
3. **Captions never below the follow row:** never below 0.765 H.
4. Elements move within their zone. Top text enters/exits by sliding or fading *downward*, never flying up into the HUD. Captions fade in and settle 10–12 px *down*, never rise.
5. One text block per zone at a time. Centre text horizontally; max width 0.72 W (0.64 W below 0.44 H so the right edge stays ≤ 0.82 W).
6. Captions may move elsewhere inside the safe box when the scene needs it (talking heads: chest height ≈ 0.52–0.62 H) — never over the face or main subject, never inside a danger zone, and fixed for the whole scene.
7. Punch-in cuts keep the eyeline at the same height (≈ 0.38–0.42 H) so the face doesn't jump between cuts.
8. Busy background: thin 2–4 px dark stroke + soft shadow, or a translucent dark pill. Never a heavy outline or a white box.

## 16:9 (1920 × 1080)

| Zone | y-range |
|---|---|
| HUD | 4–8% H |
| Headline | 10–22% H |
| Main content | 22–76% H, centred ≈ 0.48 H |
| Captions | 80–90% H |
| End screen | keep the bottom-right and the last 20 s clear for end-screen elements |

## Layout QC (before every render)

1. Have the renderer record every text box and every subject/object box per frame (e.g. a `__boxes` array in a code-built engine; for footage edits, export stills).
2. Check at every caption change and at the first, middle and last frame of every scene:
   - main subject centre within 0.36–0.58 H
   - no two text boxes overlap
   - no caption over a content box
   - no non-caption box inside Z4
   - nothing important in Z0, Z5 or the right button column
   - no text outside its own band
3. Build a contact sheet with the overlay on (green safe box; red danger: y > 0.765 H, x > 0.82 W below 0.44 H, y < 0.15 H). Any FAIL → fix and re-check.

## Multi-language notes
- RTL captions: right-aligned inside the same safe box; mirror directional motion only where direction carries meaning.
- CJK: 6–10 characters per chunk; increase line height ~10%.
- Scripts with tall ascenders/descenders (Devanagari, Thai, Arabic diacritics) need ~15% more vertical room — keep the baseline at 0.73 H and grow upward.
