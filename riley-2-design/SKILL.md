---
name: riley-2-design
description: Design and build screens in the "Riley 2" style — a cool neutral-grey light canvas where surfaces step rather than divide, near-black carries every action, one blue accent marks the thing worth looking at, content lives in nested card tiers instead of paragraphs, and product surfaces are drawn in code. The de-warmed sibling of riley-design — same bones, same type scale and spacing, but a neutral ground with no pure white, a blue accent that swaps value on inversion, tighter radii, and a grain/blur layer the ancestor does not have. Use this for ANY work that produces visible pixels on a surface declared Riley 2 — new pages, restyling, adding a section, picking a colour, sizing type, laying out a grid, choosing what animates, briefing an image or video, or verifying a screen in the browser. Triggers on "riley 2", "riley-2", "neutral light theme", "cool grey theme", "blue accent light theme", or "design"/"restyle"/"make it look"/"add a section"/"hero"/"landing page" when the target surface is Riley 2. Do NOT design from memory or default styling — read this first. When a component's SHAPE isn't specified here (testimonials, docks, footers, pricing tables, dashboards), ask the user for a reference implementation rather than inventing one — they prefer to supply one. For the existing dark app at the repo root, use obsidian-design instead.
---

# Riley 2

A cool neutral light canvas where structure comes from surfaces stepping
against each other rather than from lines dividing them. Nothing here is warm —
every ground, hairline and text tone is a true grey with a faint cool cast
picked up from the ink. Authority comes from near-black at weight 600; one
bright blue marks the single thing in a view worth looking at.

**This is `riley-design` de-warmed.** Same references, same eleven rules, same
sixteen type steps, same spacing, same motion. If you know Riley, you know
this. Four things genuinely differ, and they are the only sections worth
re-reading:

| | Riley | Riley 2 |
|---|---|---|
| Ground | warm paper `#FAF9F7` | cool neutral `#ECECEC`, no pure white |
| Accent | orange `#F05A28`, one value | blue, **`#1580C6` on light / `#1E9CF1` on dark** |
| Radii | 8 / 12 / 16 / 24 | **6 / 10 / 14 / 18** |
| Texture | none | a global grain, and a blur token for panels over content |

Everything else is a hex value. Rules 2, 4 and 4a are where the swap bites.

**References:** Loops.so (the alternating bands, the eyebrow-over-headline
rhythm, black CTA with an accent text link beside it) crossed with Sonarly (the
bento unit — a code-drawn UI fragment on a tinted panel, text below on white)
and Trackit (the diagram vocabulary: concentric rings, connector lines,
orbiting tiles).

**The failure mode** is a generic modern SaaS page: a shadow on every card, the
brand colour on every button until it means nothing, three paragraphs where a
component would have said it, and 40px of type doing the job of 56. Riley
avoided the same trap partly by being warm, which this system gives up on
purpose — so the *other* ten rules are carrying more weight here than they did
there. A Riley 2 page that ignores the surface ladder and the text budget will
land on the default much faster than a Riley page that does.

---

## The eleven rules

1. **One file holds every colour value.** Not a component, not a Tailwind
   class, not a `style={{}}`. A colour you need that isn't a token means you
   need a token or a different design.

2. **Cool neutral, never warm.** This rule is the ancestor system's inverted.
   `#FAF9F7`, `#F4F1EB`, `#EBE6DD`, `#1A1714` and every other warm neutral are
   banned outright — they don't appear in the token file, so they can't appear
   on screen. A stray warm hex is usually a token ported from `riley-design`,
   and it shows immediately: one beige card in a grey grid reads as a rendering
   bug, not a variation.

   The honest caveat: warmth was Riley's signature and the fastest way to break
   it. A neutral grey is closer to the framework default, so this system does
   *not* get to lean on its palette for distinctiveness. What separates it is
   the surface ladder (rule 3), the near-black action (rule 4) and the text
   budget (rule 8). Those are load-bearing here in a way they were merely
   important there.

3. **Every surface sits one step from its neighbour.** Paper card on linen
   ground, or linen panel inside a paper card — never same-on-same. This is
   measured, not stylistic: a hairline against a ground one tier away scores
   **1.01:1** and is invisible on a real display. See "The one-step rule".

4. **Near-black is the action. The accent is the pointer.** Primary buttons are
   `--r2-action`. The accent marks links, active state, live state, and the one
   element in a diagram the eye should land on. **There is no accent-filled
   button** — white on `--r2-accent` is 4.26:1, which clears only the
   large-text bar and fails for anything at button scale.

4a. **The accent is `#1580C6` on light and `#1E9CF1` on dark, and that is not a
   typo.** The brand blue is `#1E9CF1`; against these light grounds it measures
   2.79 / 2.51 / 2.36 / 2.10 and fails the 3.0 non-text threshold on all four,
   so a live dot or a 2px active rule in it is genuinely hard to see. `#1580C6`
   is the same hue carried down until it holds. On a dark ground the opposite
   is true — `#1580C6` measures 3.36 and fails as text — so `.r2-invert`
   brightens it back to `#1E9CF1`. **Read the token, never the hex.** See "The
   accent".

5. **Sections separate by ground change, not by a rule.** Bands alternate
   paper ↔ canvas ↔ linen. A 1px line between two full-width sections is the
   wrong instinct here — that belongs to a different system.

6. **Display is weight 600 at `-0.02em`.** Not 400, not `-0.035em`. Thin
   dark-on-light reads flimsy where thin light-on-dark reads elegant; the
   tracking that flatters a white headline on black closes up a black headline
   on white.

7. **Two shadows exist and both must be earned.** Border is the default
   elevation. A shadow means the element genuinely floats above the plane —
   over a photo, over another card, over the page. A shadow on a card that sits
   flat in the grid is the tell of a generic page.

8. **Prose is capped per unit and the cap is enforced.** A card gets a title
   and at most one sentence; a section intro gets at most two. Past that, the
   content is telling you it wants a component. See "The text budget".

9. **The payload is a drawn UI fragment, then a chart, then a generated asset —
   in that order.** Never a screenshot of our own product. See
   `references/media.md`.

10. **Measure, don't eyeball.** A screenshot proves a thing looks right; it does
    not prove a rule applied, and on light it does not prove anyone can read it.
    Run both audits. See `references/verification.md`.

11. **When you don't know what a component should look like, ask for a
    reference — don't invent one.** This system was derived from reference
    implementations and is extended the same way. See below.

---

## Asking for a reference

**The user prefers giving a reference over having one invented, and has said so
explicitly. Asking is encouraged, not an imposition.** Every rule in this file
was derived from real reference implementations; a component built from
imagination is the one part of a screen that won't match the rest.

### When to ask

Ask when you're about to build a component this file doesn't specify and you'd
be guessing at its *shape* — not its colour or type, which the tokens already
decide. Concretely: testimonial walls, docks, footers, pricing tables,
comparison tables, changelogs, blog indexes, empty states, onboarding flows,
data tables, command palettes, dashboards, navigation patterns beyond a simple
bar.

The test: **could two competent designers produce structurally different things
from this brief?** If yes, ask. If the answer is fully determined by
"Components" and "Section patterns" below, build it.

### How to ask

Ask *before* building, not after — a rewrite costs more than a question. Be
specific about what you're stuck on, and say what you'd do otherwise so the user
can just confirm if that's fine:

> Building the pricing section. Riley 2 specifies the card, the chosen-plan
> border and the segmented control, but not the plan-comparison layout — 3-up
> cards, a feature matrix, or cards plus a matrix below. Do you have a
> reference? Otherwise I'll do 3-up cards with `--r2-line-ink` on the
> recommended plan.

One question, one component, with a default attached. Don't batch six questions
into a wall, and don't block on the answer — build everything that doesn't
depend on it first.

### What to do with the answer

A reference is a **source to derive from, not a file to copy**. Extract the
structure — the tiers, the grid, the hierarchy, what's a chip versus a row — and
re-express it in Riley 2's tokens and recipes. A pasted reference brings cool
greys, its own type scale, `style={{}}` colours and its own accent, all of which
break rule 1 and rule 2 on contact.

Then **write down what you learned**: add the pattern to "Components" or
"Section patterns" in this file. A reference used once and forgotten means the
next component gets guessed at again.

Where a reference contradicts a rule here, say so rather than silently picking
one. The references this system came from disagree with it in at least three
places — see the notes under "Components" and "Dark bands" — and those
disagreements were resolved deliberately, not by accident.

---

## Colour

Values live in the token file (`assets/tokens.css` is paste-ready). Reproduced
here so you can reason about them — never copy a hex into a component. Every
contrast figure below was computed, not estimated; the script that produced
them is in `references/light-surfaces.md`.

### Grounds — four neutral levels

| Token | Value | Use |
|---|---|---|
| `--r2-paper` | `#F7F8F8` | Card faces, and the brighter of two alternating bands. |
| `--r2-canvas` | `#ECECEC` | Page ground. The default. |
| `--r2-linen` | `#E5E5E6` | Tinted panel inside a card; the dimmer alternating band. |
| `--r2-inset` | `#D8D9DC` | Wells — code blocks, empty states, the deepest recess. |

Two things about this ladder that differ from the ancestor's and matter in
practice:

- **There is no pure white.** `--r2-paper` is `#F7F8F8`, one step down. That is
  deliberate: the page ground is `#ECECEC` rather than near-white, so a card
  needs headroom *above* the page to read as lifted, and `#FFFFFF` is then held
  in reserve — it appears only as `--r2-on-action`, the text on a black button.
  A stray `background: #fff` on a card flattens the one mechanic the system
  runs on.
- **The names still say "linen" and "paper."** They're inherited from
  `riley-design` so that recipes port across unchanged, and they no longer
  describe anything. Read them as tier 1 / 2 / 3 / 4.

The ladder is proportioned like Riley's, step for step — `paper→canvas` 1.11,
`canvas→linen` 1.07, `linen→inset` 1.12 — but spans slightly wider overall
(1.33 against Riley's 1.24). A neutral ground gives the eye no hue cue to
separate two tiers with, only lightness, so it needs marginally more of it.

### The one-step rule

An element must sit **at least one tier away** from whatever it sits on. The
reason is measurable — `--r2-line` against each ground:

| Ground | Hairline contrast |
|---|---|
| `--r2-paper` | 1.34:1 |
| `--r2-canvas` | 1.21:1 |
| `--r2-linen` | 1.14:1 |
| `--r2-inset` | **1.01:1** |

A bordered card on `--r2-inset` has no visible border — and at 1.01 it is
*more* invisible than the ancestor's 1.05, because the ladder sits lower and a
hairline has less room above `--r2-inset` before it stops being a hairline and
starts being text. So: paper card on linen, linen panel on paper, inset well
inside a linen panel. Never a linen card on a linen band with a hairline and a
hope.

### Hairlines

| Token | Value | Use |
|---|---|---|
| `--r2-line` | `#D5D8DC` | Default border: cards, rows, table rules, inputs. |
| `--r2-line-strong` | `#BEC3C9` | Hover state of a bordered control. |
| `--r2-line-ink` | `#0F141A` | The one border meant to be *chosen* — the highlighted plan, the selected card. Near-black, not accent. |

### Text — four levels

| Token | Value | Worst-ground contrast | Use |
|---|---|---|---|
| `--r2-ink` | `#0F141A` | 13.11:1 | Headlines, values, anything asserted. Near-black, never `#000`. |
| `--r2-body` | `#4A515B` | 5.68:1 | All running prose. The default body colour. |
| `--r2-muted` | `#5C636D` | 4.30:1 | Secondary copy and metadata. **AA on paper, canvas and linen** — see below. |
| `--r2-faint` | `#8A9099` | 2.28:1 | **Never text.** Disabled controls, icon strokes, decorative rules. |

Two traps here, both specific to light themes and both the direct cause of
inaccessible "clean" pages:

- **`--r2-muted` is not universal, but it is more universal than Riley's.** It
  passes AA on `--r2-paper` (5.70), `--r2-canvas` (5.14) and `--r2-linen`
  (4.82), and fails only on `--r2-inset` (4.30). Riley's failed on *two*
  grounds; this one fails on one. Use `--r2-body` for secondary copy in a well.
  The rule is genuinely different from the ancestor's, not a restatement of
  it — don't carry "paper and canvas only" across from memory.
- **Porting `--ob-muted` from a dark system is the mistake to avoid.** In
  Obsidian, grey body copy against a white headline is doing real work. Inverted
  onto light it produces grey-on-white body text that measures under 4.5:1 —
  the single most common accessibility failure in this genre. Body copy here is
  `--r2-body`, which is dark enough to read and light enough to sit below the
  headline.

### The accent — one hue, three jobs, and it changes value on inversion

| Token | Value (light) | Use |
|---|---|---|
| `--r2-accent` | `#1580C6` | **Marks, not text.** Live dot, active-tab rule, progress fill, chart series, the one icon tile. 3.01:1 at worst. |
| `--r2-accent-text` | `#0B5E99` | The AA-safe variant for **any accent-coloured text or link**. 4.84:1 at worst. |
| `--r2-accent-solid` | `#1272B4` | The one fill that carries white text (5.13:1). For an accent control that genuinely must be filled — rare. |
| `--r2-accent-wash` | `#E7F3FD` | Chip and callout background. Pair with `--r2-accent-text`. |
| `--r2-accent-line` | `rgba(21,128,198,0.35)` | Border of an accent-marked object. |

**The three jobs: link, active/live, focal point.** If you can't name which one
a blue thing is doing, it shouldn't be blue.

**Why `--r2-accent` is not the brand's `#1E9CF1`.** That value is a *light*
blue. Against these grounds it measures 2.79 / 2.51 / 2.36 / 2.10 — it fails
WCAG 1.4.11's 3.0 floor for non-text on **all four**, where Riley's orange
cleared it on paper at 3.39. That isn't an aesthetic judgement: a 6px live dot
or a 2px active rule in `#1E9CF1` on `#ECECEC` is genuinely hard to see.
`#1580C6` is the same hue carried down until it holds at 3.01 on the worst
ground, which buys back the single-token rule — one accent, usable as a mark
anywhere, no second token to remember.

**`#1E9CF1` is not discarded — it is the dark-band value.** Inside
`.r2-invert` the accent brightens to it, where it clears AA as *text* at 4.82.
The darkened `#1580C6` would fail there (3.36), so the swap is required in both
directions. This is the inverse of the ancestor system, where the accent was
native to light and brightened for dark: here it is native to **dark** and
darkens for light. The practical rule: read the token, never the hex, and never
hardcode either value.

**Why there is no accent button.** White on `--r2-accent` is **4.26:1** — it
clears the 3.0 large-text bar and fails the 4.5 body-text bar, which is exactly
the wrong side of the line for a button label. Darkening further lands on
`--r2-accent-solid`, which competes with `--r2-action` for the same meaning at
button scale. Both the palette and all three references independently arrive at
the same answer: the button is black, and the accent sits beside it as a text
link.

If you genuinely need a filled accent control — a small toggle, a tag — put
`--r2-ink` on `--r2-accent` (**4.35:1**), not white. It clears AA with almost
no margin, so keep it to short labels at `--r2-sm` or larger and never to a
paragraph. Inside `.r2-invert` the same pairing is 6.24:1 because the accent
brightens there — a dark-band toggle looking comfortable is not evidence the
light one is.

### Action

| Token | Value | Use |
|---|---|---|
| `--r2-action` | `#0F141A` | Primary button fill. 18.50:1 with white. |
| `--r2-action-hover` | `#262E38` | Hover. Lightens — on light grounds, a black control hovering *lighter* reads as pressed-ready; darkening reads as dead. |
| `--r2-on-action` | `#FFFFFF` | Text on the above. The system's only pure white. |

### Semantic — four, and they are not the accent

| Token | Value | Wash | Worst-ground |
|---|---|---|---|
| `--r2-positive` | `#1A6B42` | `#E9F3EE` | 4.61:1 |
| `--r2-caution` | `#795005` | `#F7F0DF` | 5.02:1 |
| `--r2-critical` | `#AC2A19` | `#F8ECEA` | 4.80:1 |
| `--r2-info` | `#17548F` | `#E9F0F8` | 5.51:1 |

All four carry white text on their solid fill. **Unlike Obsidian, red is
permitted here** — a light product page reads a red badge as a status, not as
blame, and the references all use one. It still isn't for a rejected item: a
discarded thing goes `--r2-faint` and stops mattering. Reserve `--r2-critical`
for a genuine failed state or destructive confirmation.

**The collision moved, and this is the easiest thing to get wrong when porting
from Riley.** There, red `--r2-critical` sat too close in hue to the orange
accent. Here the accent is blue, so red is safe and **`--r2-info` is the
hazard** — a blue info badge inside an accent-marked card is indistinguishable
from an accent mark. Prefer dropping `--r2-info` from a page entirely and
letting the accent carry informational emphasis; if you keep it, never put an
info badge inside an accent-marked card.

### Chart palette

Six categorical series, tuned to sit on neutral grounds without any of them
reading as the accent. `--r2-series-1` through `--r2-series-6` in the token
file. Two changes from the ancestor's set, both forced:

- **Series 1 is the accent *family*, not `--r2-accent`.** Riley set series 1 to
  the accent itself on the grounds that the primary series is the focal point.
  Raw `#1E9CF1` scores 2.36 on linen and would vanish as a 2px line, so series
  1 is `#1478BE` — the same argument, a value that survives it.
- **Series 2 is violet, not navy.** A second blue beside a blue accent reads as
  two states of one series rather than two series.

Before building any chart, read the **`dataviz`** skill — it owns chart form,
palette validation and mark specs; Riley 2 only supplies the ground, hairline
and type tokens the chart sits in.

---

## Typography

**Geist** (display, UI, body) and **Geist Mono** (metadata only). Already loaded
in this repo. No third face.

If Geist is unavailable, in order: Instrument Sans, Schibsted Grotesk, Onest.

### Scale

**Sixteen steps in four tiers, and there is no seventeenth.** A size that is not
one of these tokens is a bug — see "Closing the scale".

**Display tier** — weight 600, `--r2-tracking-display`. Headings only.

`--r2-w-bold` (700) is permitted on the `--r2-display` step **only**, and it's
a genuine coin-flip: half the reference set sets the hero bold and half sets it
semibold. Section headings are semibold in every calm reference and bold only in
the loudest one — a bold `--r2-h1` tips the page from restrained into shouty.
Pick one for the hero and use it on every page.

| Token | Value | Use |
|---|---|---|
| `--r2-display` | `clamp(44px, 5.2vw, 64px)` | Hero headline. One per page. |
| `--r2-h1` | `clamp(32px, 3.4vw, 44px)` | Section headline. |
| `--r2-h2` | `clamp(24px, 2.2vw, 32px)` | Sub-section, panel title. |
| `--r2-h3` | `20px` | Card title. |
| `--r2-lead` | `19px` | Hero subcopy and section intros only. Weight 400. |

**Text tier** — weight 400, `--r2-tracking-snug`.

| Token | Value | Use |
|---|---|---|
| `--r2-sub` | `17px` | The step between body and lead: pulled excerpt, composer, a card title too small for `--r2-h3`. |
| `--r2-body` | `16px` | Running prose. |
| `--r2-sm` | `14px` | Dense UI, buttons, table cells, secondary copy. |
| `--r2-xs` | `13px` | Figure notes, small buttons, tooltip lines. |

**Meta tier** — mono, weight 500, `+0.08em`, uppercase.

| Token | Value | Use |
|---|---|---|
| `--r2-meta` | `12px` | The layer's home size. |
| `--r2-meta-sm` | `11px` | Micro-label inside another element. |
| `--r2-meta-xs` | `10px` | Chips, citation superscripts, tags. |

The two below 12px are for labels that sit *inside* another element. Never set
a line that has to be read at 10 or 11px.

**Figure numerals** — mono, weight 500, `--r2-tracking-fig`, leading `1`. A
separate tier because a number is not a heading: mono so digits are tabular.

| Token | Value |
|---|---|
| `--r2-fig-xl` | `clamp(36px, 3.6vw, 52px)` |
| `--r2-fig-lg` | `40px` |
| `--r2-fig-md` | `30px` |
| `--r2-fig-sm` | `24px` |

### Tracking and leading

- Display: `-0.02em`, leading `1.04`.
- h1/h2: `-0.015em`, leading `1.12`.
- Body and UI: `-0.008em`, leading `1.65`.
- Mono metadata: `+0.08em`, uppercase, leading `1.4`.
- Figure numerals: `-0.01em`, leading `1`.

Two deliberate departures from a dark system, both because the ink is now dark
and the ground is now bright:

- **Tracking is roughly half as tight.** `-0.035em` on a white-on-black headline
  is confident; the same value on black-on-white closes the counters and reads
  cramped. `-0.02em` is the ceiling.
- **Body leading is looser — `1.65`, not `1.6`.** Dark text on a bright ground
  needs marginally more air to stay comfortable at length.

**Leading is seven values, same as sizes are sixteen.**
`--r2-leading-display` `1.04` · `--r2-leading-flat` `1` · `--r2-leading-tight`
`1.12` · `--r2-leading-snug` `1.3` · `--r2-leading-meta` `1.4` ·
`--r2-leading-lead` `1.5` · `--r2-leading-body` `1.65`. Nothing between them. A
1.55 or a 1.7 in a recipe is how one size ends up rendering at four different
leadings on one page — the single most common way a set of screens stops
looking like one system while every individual screen still looks fine.

### Closing the scale

A scale that lists sixteen steps and silently tolerates a seventeenth is not a
scale. Run this per route, at 1440px **and** 1280px:

```js
// In the Playwright MCP. Anything in offScale/offLead is a bug.
// Resolve tokens THROUGH THE BROWSER — four are clamp()s, so their real value
// depends on the viewport. A hardcoded list plus a tolerance band gets this
// wrong in both directions: a clamped token sitting just under its own max
// reads as off-scale, while a genuine stray 15px hides inside the band.
const TOKENS = ['--r2-display','--r2-h1','--r2-h2','--r2-h3','--r2-lead','--r2-sub',
  '--r2-body','--r2-sm','--r2-xs','--r2-meta','--r2-meta-sm','--r2-meta-xs',
  '--r2-fig-xl','--r2-fig-lg','--r2-fig-md','--r2-fig-sm'];
const probe = document.createElement('span');
probe.style.cssText = 'position:absolute;visibility:hidden';
document.body.appendChild(probe);
const SCALE = new Set(TOKENS.map(t => {
  probe.style.fontSize = `var(${t})`;
  return +parseFloat(getComputedStyle(probe).fontSize).toFixed(2);
}));
probe.remove();

const LEAD = new Set([1, 1.04, 1.12, 1.3, 1.4, 1.5, 1.65]);
const EXEMPT = /r2-watermark/;              // your commented exceptions, if any
const offScale = [], offLead = [];
document.querySelectorAll('body *').forEach(el => {
  if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
  const cs = getComputedStyle(el);
  const fs = +parseFloat(cs.fontSize).toFixed(2);
  const ratio = Math.round((parseFloat(cs.lineHeight) / fs) * 100) / 100;
  const cls = typeof el.className === 'string' ? el.className : el.tagName;
  if (EXEMPT.test(cls)) return;
  if (!SCALE.has(fs)) offScale.push(`${fs}px ${cls}`);
  if (!LEAD.has(ratio)) offLead.push(`${fs}px/${ratio} ${cls}`);
});
return { offScale: [...new Set(offScale)], offLead: [...new Set(offLead)] };
```

Scroll to the bottom and wait before sampling, or every not-yet-revealed
section reports whatever it inherits rather than what it will paint.

Two lessons carried in from auditing a real product built this way:

- **The overflow concentrates just below `--r2-body`.** 15px is where
  "slightly smaller than body" lands when there's no named step. `--r2-sm` and
  `--r2-xs` exist to absorb it.
- **Tailwind arbitrary values are the leak.** `text-[15px]` reads as harmless
  and bypasses the whole system. The `.r2-sub` / `.r2-sm` / `.r2-xs` recipe
  classes exist so a component always has a token-backed way to say a size.

Deliberate exceptions must be *unrepeatable and commented*. If an exception
could plausibly get a second consumer, it's a missing token, not an exception.

### The metadata layer

Mono, 12px, uppercase, `+0.08em`, `--r2-muted`. It carries ids, counts,
domains, timestamps, section labels and status. It never carries a sentence —
uppercase mono at sentence length is unreadable. If your mono string has a verb
in it, it belongs in sans.

---

## Layout and rhythm

- Container `1200px`, gutter `40px`. `--r2-container-wide` `1320px` for
  chart-bearing or four-up sections only.
- Section padding `128px` standard, `96px` for a tight pairing, never below 80.
  Deliberately tighter than a hairline system: a card-dense page carries its own
  internal whitespace, and 160px on top of that reads as a broken page rather
  than a generous one.
- Radii: `--r2-r-sm` `6px` chips · `--r2-r-md` `10px` rows and inner panels ·
  `--r2-r-lg` `14px` cards · `--r2-r-xl` `18px` large panels and hero cards ·
  `--r2-r-pill` `999px` buttons and badges only. **Tightened one notch from
  the ancestor's 8/12/16/24.** 24px on a card is friendly; 18px is assured, and
  on a cool ground that difference carries more weight than it did on warm
  paper — warmth was doing the softening there, so the geometry did not have
  to. Take the warmth out and a generous radius stops reading as approachable
  and starts reading as unshaped.
- **Radius decreases as you nest.** A `--r2-r-md` panel inside a `--r2-r-lg`
  card. Equal radii nested read as a mistake; a larger radius inside a smaller
  one reads as a bug.
- Grids: two-up asymmetric (`420px` + `1fr`) for explanation-plus-artifact;
  three-up for cards; four-up only for numerals or logos.
- **Bento is the house grid.** A 2-column grid where one card spans both columns
  is the default feature layout — it breaks the monotony of an even grid without
  needing a second section.

---

## Elevation — the two-shadow budget

| Token | Use |
|---|---|
| `--r2-lift` | An element that floats over another element or a photo. Stat cards over a hero image, a hovering row, an active segmented thumb. |
| `--r2-lift-panel` | An element that floats over the page: modal, popover, command palette, a hero product panel. |

Both are keyed to `--r2-ink` — `rgba(15,20,26,…)`, the same hue family as the
text. The ancestor's reasoning inverts here: Riley tinted its shadows *warm*
because a neutral-black shadow on warm paper greys the paper at the edges. This
ground is already a neutral grey, so a warm shadow is the thing that reads
wrong — it puts an uncontrolled warm cast on a cool ground, which is rule 2
broken from the other direction. A shadow ported straight from `riley-design`
is the most likely way that happens.

**Everything else uses a border.** Before adding a shadow, answer: *what is this
floating above?* If the answer is "nothing, it's in the grid", it gets
`--r2-line` and no shadow.

---

## Texture and blur

Two things Riley doesn't have. Both are narrow, and both are easier to get
wrong here than they would be on warm paper.

### Tooth — the grain

**One `body::before`, fixed, `pointer-events: none`, at `--r2-tooth-opacity`
(`0.018`). Never per-section** — per-section grain restarts the noise and
produces a visible seam at every band boundary.

It does not move, which is what keeps it clear of `motion.md`'s ban on ambient
motion rather than being an exception to it.

**0.018 is a ceiling, not a starting point.** Grain is noise added to *both*
sides of every hairline boundary, and `--r2-line` clears its ground by as
little as 1.14 on linen and 1.01 on inset. Raise the alpha and the structure
goes before the texture does — the page loses its card edges and gains a haze,
which is the exact trade this system can least afford.

There's also a perceptual catch. On warm paper, grain reads as *stock*: it
agrees with what the ground is already implying. On cool neutral grey nothing
is implying paper, so the same texture reads as screen noise or a dirty panel.
**If it looks like dirt rather than tooth, remove it — don't raise the alpha.**
Inside `.r2-invert` it is disabled outright (`--r2-tooth-opacity: 0`): on dark
it reads as film and competes with the scrim on any media.

Content must out-stack it — `body > * { position: relative; z-index: 2 }`.
Without that the grain sits *on* the text, which is invisible in a screenshot,
faintly muddy on a real display, and almost impossible to diagnose later.

### Blur — panels over content

`--r2-blur` (`16px`) with `--r2-scrim` (`rgba(247,248,248,0.78)`), via
`.r2-blurred`.

**Only for a surface floating over *content*** — command palette over a list,
modal over a dimmed page, sticky header overlapping a scroll. Blurring a flat
`--r2-canvas` band produces `--r2-canvas`: same pixels, one extra compositor
layer, no benefit. That makes blur rarer here than the pattern's popularity
suggests.

Three non-negotiables, all from `light-surfaces.md` §2.6:

- **Text on it is `--r2-ink` only.** `--r2-body` over a 0.78 scrim on dark
  content measures **4.45** — a fail, by a margin small enough to look fine.
- **The scrim never drops below 0.6.** At 0.78, `--r2-ink` holds 10.28:1 even
  when the content behind is pure black. That guarantee is what the number buys.
- **Always ship the `@supports not (backdrop-filter: blur(1px))` fallback to an
  opaque ground.** Without blur, a translucent panel puts sharp text over sharp
  text — worse than no effect, and invisible to you if your browser supports it.

**The §1 contrast audit cannot check any of this.** It walks up to the first
non-transparent background, finds the scrim, and measures against it as though
it were opaque. A blurred panel passes repeatably while being unreadable. This
is the one surface in the system where the script is not the last word.

---

## Components

Recipes live in a single stylesheet (`assets/recipes.css` is paste-ready).
**Tailwind is for layout only** — flex, grid, spacing, sizing.

- **Button.** Sans, weight 500, `--r2-sm`, pill radius. *Primary:* `--r2-action`
  fill, white text; hover lightens to `--r2-action-hover`. *Secondary:*
  transparent with `--r2-line-strong` border; hover fills `--r2-linen`.
  *Link:* `--r2-accent-text` plus an arrow that translates on hover — this is
  the accent's main job and it appears beside the primary constantly.
  Exactly one primary visible per viewport. **The references disagree with that
  last clause** — two of them put a filled black CTA in the nav *and* another in
  the hero, both reading "Get started free". Keep the rule anyway: hold the
  header's CTA back until the hero's has scrolled out. Two identical primaries
  in one viewport is a real ambiguity, not a house style.
- **Eyebrow.** Two variants, and the choice is per-page not per-section.
  *Plain:* `--r2-sm`, `--r2-muted`, above the headline. *Pill:*
  `--r2-accent-wash` fill, `--r2-accent-text`, pill radius. **Never rotate the
  pill's hue per section** — the third reference does this and it's the one
  thing from it not to copy; it turns the accent into decoration.
- **Credibility badge.** An eyebrow carrying a borrowed logo — "Backed by
  <investor>", "SOC 2". Deliberately **neutral, not accent**: the claim is
  already doing its own work and tinting it spends the accent for nothing.
- **Card.** `--r2-paper` fill, `--r2-line` border, `--r2-r-lg`. The base unit.
- **Bento card.** The house unit: a `--r2-linen` panel holding a drawn UI
  fragment on top, `--r2-paper` with title and one sentence below. Sonarly's
  pattern, and the best answer to "how do I explain this without a paragraph".
- **Icon card.** The bento's sibling, for an **abstract** concept with no UI to
  draw — deliverability, compliance, uptime. One 64px line icon at 3px stroke in
  `--r2-accent`, centred in a 256px empty area, no tinted panel. The accent is
  legitimate here because it is a *mark*: 3.01:1 clears the 3.0 threshold for
  graphical objects, though it would fail as a label. Note there is **no
  headroom** in that figure — an icon card on `--r2-inset` sits exactly at the
  line, which is one more reason the one-step rule is not optional. Reach for
  the bento first — an icon is for when there is genuinely nothing to show.
- **Hint line.** `--r2-xs` in `--r2-muted`, directly under a CTA pair: "No card
  required", "One command to install". This is text that *earns* its place — it
  answers the objection the button just raised. Rule 8 is about useless text,
  not short text.
- **Chip.** `--r2-r-sm`, mono `--r2-meta-xs` uppercase. Neutral: `--r2-linen`
  fill, `--r2-line` border. Accent: `--r2-accent-wash` + `--r2-accent-text`.
  Semantic: the matching wash + solid pair.
- **Live dot.** 6px, `--r2-accent`, the only pulsing thing in the system.
- **Active-tab rule.** 2px, `--r2-accent`.
- **Focus ring.** 2px `--r2-accent` outline at 2px offset. A focus ring is a
  graphical object carrying meaning, so 3.0 is a floor, not a preference —
  which is precisely why the accent was darkened to `#1580C6`. At the brand
  `#1E9CF1` this ring measures 2.51 on the page ground and is, for some
  readers, simply not there.
- **Blurred panel.** `.r2-blurred` — `--r2-scrim` over `backdrop-filter:
  blur(var(--r2-blur))`, `--r2-line` border, `--r2-r-xl`, `--r2-lift-panel`.
  For a surface floating over **content**: command palette, modal, a sticky
  header overlapping a list. Not over a flat band — blurring `--r2-canvas`
  produces `--r2-canvas` and costs a compositor layer for nothing. Text on one
  is `--r2-ink` only.
- **Segmented control.** `--r2-linen` track, `--r2-paper` thumb with
  `--r2-lift`, pill radius. The thumb is the one place a shadow is doing
  affordance work rather than decoration.
- **Accordion row.** Bottom border only, no card — the fourth reference's FAQ
  pattern. Cards around accordion rows double the border count for nothing.
- **Input / composer.** `--r2-paper`, `--r2-line` border; focus swaps to
  `--r2-accent-line` and adds a 3px `--r2-accent-wash` ring.

Every interactive element ships hover, `:focus-visible`, active and disabled
**at build time**, not in a polish pass. Focus rings must not inherit a hover
transition — set `transition: none` in the `:focus-visible` rule.

---

## Section patterns

Compose pages from these. Each names its media obligation — see
`references/media.md`.

| Pattern | Ground | Media obligation |
|---|---|---|
| **Hero** | `--r2-paper` | A product panel with `--r2-lift-panel` and the one permitted `.r2-bloom`, or a generated still. Photography allowed here only. |
| **Logo marquee** | inherits hero | None. Edge-masked, pauses on hover, real logos only. |
| **Bento feature grid** | `--r2-canvas` | One drawn UI fragment per card. Never stock, never a screenshot. |
| **Two-up explanation** | `--r2-paper` | One artifact — chart, diagram or fragment — in the wide column. |
| **Step / journey** | `--r2-linen` | Connector-linked step cards. The connector is `--r2-line`; the active step is accent-marked. |
| **Stat row** | `--r2-paper` | None. Figure-tier numerals counting up on reveal. |
| **Pricing** | `--r2-canvas` | None. The chosen plan gets `--r2-line-ink`, not accent. |
| **FAQ** | `--r2-paper` | None. Bottom-border rows. |
| **Closing CTA** | dark band | See below. |
| **Footer** | dark band | See below. |

---

## Dark bands

Riley 2 is a light system with **inverted bands**, not a dual-theme system. There
is no toggle and no `prefers-color-scheme` branch.

A band inverts by adding `.r2-invert`, which **remaps the same token names** to
dark values inside that subtree. Components don't know they're inverted — a
`.r2-card` looks correct in both. Never write a `.r2-card--dark`.

**Which sections earn it.** Inversion is punctuation, not decoration:

- The **closing CTA** — the page's one deliberate change of voice.
- The **footer** — anchors the page.
- **At most one** mid-page band, and only where the content is genuinely a
  different register: a testimonial wall, a "how it works" deep-dive, a
  security section.

Three or more dark bands and the page stops being a light page. Two adjacent
dark bands must merge into one.

**Provenance, because this is the one section with no reference behind it.**
None of the four reference implementations uses a dark band anywhere — their
closing CTAs are on white, on off-white, or in a pale gradient panel.
Inversion is here because it was asked for, and the placement above is reasoned
rather than observed. **If a dark band doesn't land, this is the first place to
ask for a reference** (rule 11) rather than iterate on a guess.

One thing the references *are* unanimous about: **the closing CTA carries almost
no text.** The tightest is a single `--r2-display` line and one button, with no
subcopy at all. Whatever ground it sits on, don't pad it.

Inside a dark band the accent stops needing help entirely. `#1E9CF1` clears AA
as text on every dark ground (4.82 worst), so **both** `--r2-accent-text` and
`--r2-accent` remap to the raw brand blue `#1E9CF1`. This is the one place the accent gets to be itself — which is
the inverse of Riley, where the accent was usable on light and had to be
*brightened* for dark. Here it's native to dark and has to be darkened for
light.

---

## The text budget

The rule is **no useless text**, not *minimal text*. Where the situation
genuinely demands prose — an explanation, a caveat, a real argument — write it
properly and give it room. What's banned is filler: the sentence that restates
the headline, the paragraph that lists what a component beside it already shows.

Budgets, which are defaults to argue against rather than hard limits:

| Unit | Budget | If you're over it |
|---|---|---|
| Card | Title + 1 sentence | The extra sentence is usually a chip, a stat, or a row in the drawn fragment. |
| Section intro | 2 sentences | Split the section, or move the detail into the artifact. |
| Step in a journey | Title + 1 line | Steps that need paragraphs aren't steps. |
| Hero subcopy | 2 lines | Cut to the claim. |
| Long-form band | Uncapped | Genuinely explanatory content — give it a `680px` measure and `--r2-leading-body`. |

**What to reach for instead of a sentence:**

| The sentence says… | Use |
|---|---|
| "It supports X, Y and Z" | A chip row |
| "It's fast / cheap / accurate" | A figure-tier numeral with a unit and a source |
| "Here's how the flow works" | Connector-linked step cards |
| "The data shows a trend" | A chart (read `dataviz` first) |
| "The interface looks like this" | A drawn UI fragment — never a screenshot |
| "These things relate to each other" | A ring diagram or a two-column mapping |
| "This is verified / live / failed" | A chip or a live dot |

---

## Reference files

Read the one you need; don't read them all up front.

| File | Read it when |
|---|---|
| `references/light-surfaces.md` | Picking any colour pairing, or before shipping. Contrast, glare, shadow tinting, and the inversion mechanics. **Light-specific and the one with no Obsidian equivalent.** |
| `references/motion.md` | Adding any animation, scroll behaviour, reveal, or transition. |
| `references/media.md` | Deciding what fills a visual area — fragment, chart, image, video, or slot. |
| `references/higgsfield.md` | Writing a generative brief, or generating/swapping real assets. |
| `references/verification.md` | Before calling any screen done. The Playwright MCP loop. |
| `references/pitfalls.md` | Something applied in the stylesheet but not on screen. Read this **first** when debugging CSS that "should work". |

`assets/tokens.css` and `assets/recipes.css` are paste-ready starting points.

---

## Setting this up in a new project

1. Paste `assets/tokens.css` into your token file, on `:root`. The
   `.r2-invert` block must come after it in the same file.
2. Paste `assets/recipes.css`. **Import it into `@layer components`**, not
   unlayered — see `references/pitfalls.md` §1. This is not optional; unlayered,
   a `.r2-card { margin: 0 }` silently beats every Tailwind spacing utility on
   the same element.
3. Load Geist + Geist Mono as CSS variables (`next/font/google` exposes both).
4. Tailwind v4 is CSS-first — do **not** re-declare colours in an `@theme`
   block. Tailwind supplies layout utilities only; every colour comes from the
   token file.
5. Check for global `@layer base` rules that hard-code an accent —
   `:focus-visible` and `::selection` are the usual offenders.
6. Grep for **warm** neutrals before you ship — this is the ancestor's grep
   inverted, and the likeliest source of a hit is a value ported from
   `riley-design`:
   `#faf9f7|#f4f1eb|#ebe6dd|#e7e1d7|#d6cec0|#1a1714|#57514a|#776e64|#8c8175|#f05a28|#ae3d12|#c43f15|#fdf0ea|stone-\d{2,3}|amber-\d{2,3}|orange-\d{2,3}`
   Any hit is rule 2 broken. Also grep `rgba(61, 48, 36` — Riley's warm shadow
   tint, which survives a find-and-replace on `--rl-` because it isn't a token
   reference.
7. Grep `#fff|#ffffff|white` outside the `--r2-on-action` declaration. Pure
   white is button text only; on a card it flattens the surface ladder.

---

## Checklist before calling a screen done

- [ ] No colour value outside the token file.
- [ ] Zero warm neutrals — grep passes, including `rgba(61, 48, 36`.
- [ ] No pure white outside `--r2-on-action`.
- [ ] Every surface is one tier from what it sits on.
- [ ] No hardcoded `#1580C6` or `#1E9CF1` — the accent swaps on inversion, so
      a literal breaks in exactly one band and nowhere else.
- [ ] No `--r2-info` badge inside an accent-marked card.
- [ ] Grain is one `body::before`, not per-section, and `--r2-tooth-opacity`
      is at or below 0.018.
- [ ] Every `backdrop-filter` surface has an `@supports not` opaque fallback,
      and carries `--r2-ink`, never `--r2-body`.
- [ ] Exactly one primary button visible per viewport, and it is near-black.
- [ ] Every accent thing is a link, an active/live state, or a focal point — named out loud.
- [ ] Accent *text* uses `--r2-accent-text`, never `--r2-accent`.
- [ ] `--r2-muted` does not appear on `--r2-linen` or `--r2-inset`.
- [ ] Display headline ≥ 44px at weight 600 with `-0.02em`.
- [ ] Sections separated by a ground change, not a rule.
- [ ] Every shadow names what it floats above; everything else has a border.
- [ ] Radius decreases as you nest.
- [ ] No card exceeds title + one sentence without a reason.
- [ ] Mono carries no sentences.
- [ ] At most two dark bands, non-adjacent.
- [ ] At most one `.r2-bloom`, on the hero panel.
- [ ] Any component whose shape was invented rather than specified or referenced
      is called out in the summary — not shipped silently. See rule 11.
- [ ] Every interactive element has hover, focus-visible, active, disabled.
- [ ] Focus rings snap — no transition.
- [ ] Ambient motion stops under `prefers-reduced-motion`; auto-advancing
      content resolves to a static full state, not a frozen partial one.
- [ ] Space reserved for anything that streams or arrives late.
- [ ] Read at 1440px **and** 1280px, and *measured* — type audit and contrast
      audit both clean. See `references/verification.md`.

---

## Appendix — this repo

**Riley 2 has no directory yet, and that is deliberate — ask before assuming
one.** It was authored as a de-warmed alternative to `riley-design`, not as a
replacement for any shipped surface, and nothing in the tree is built on it.
Every other light system here already owns its ground:

| System | Owns | Prefix |
|---|---|---|
| `obsidian-design` | repo root — `app/`, `components/`, `styles/` | `--ob-*` |
| `audacious-design` | `experimentalFrontend/` | `--ad-*` |
| `riley-design` | superseded by `audacious-design` | `--rl-*` |
| `audacity_obs` | any surface explicitly declared Audacity | `--au-*` |
| **Riley 2** | **nothing yet** | `--r2-*` |

So before building anything in this system, get the target named — a new route,
a trial directory, or a decision to displace `audacious-design` in
`experimentalFrontend/`. Do not quietly restyle a surface another skill owns; a
`--r2-*` variable in a file that belongs to Obsidian or Audacious is a mistake
in exactly the way a `--ob-*` variable in `experimentalFrontend/` is.

When a home is chosen, wire it the same way as its siblings:

| Thing | Where |
|---|---|
| Tokens | `<scope>/styles/tokens.css`, on `:root`, with `.r2-invert` following in the same file |
| Recipes | `<scope>/styles/riley-2.css`, imported `layer(components)` |
| Components | `<scope>/components/` |
| Copy | `<scope>/lib/content/` |
| Fonts | Geist + Geist Mono in the app's `layout.tsx` |

**Relationship to `riley-design`.** Riley 2 is a palette fork, not a redesign.
The type scale, radii, spacing, motion values, component recipes and section
patterns are byte-identical, so a Riley component ports by renaming `--rl-` to
`--r2-` — with three exceptions the rename will not catch, all documented
above: the warm shadow tint `rgba(61, 48, 36, …)`, any hardcoded `#FFFFFF`
card background, and the radii, which are one notch tighter here. Riley's own
radius *tokens* rename cleanly; a literal `border-radius: 24px` does not.

**Both older systems remain superseded.** `deep-canopy-design` and
`dark-luxury-design` describe systems this repo has moved off. Fall back to
`clean-design` only for a specific pattern Riley 2 doesn't cover, and translate
its greys onto the four-tier neutral ladder on the way in — `clean-design`'s
greys are close enough to Riley 2's to look right while sitting off-ladder,
which is worse than an obvious mismatch because nothing flags it.
