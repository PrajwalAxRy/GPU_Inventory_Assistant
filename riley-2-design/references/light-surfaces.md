# Light surfaces

Read this when picking any colour pairing, and again before shipping a screen.

Light themes fail differently from dark ones. A dark screen that's wrong looks
wrong — muddy, low-contrast, obviously broken. A light screen that's wrong looks
*fine* and is unreadable: grey-on-white body copy at 3.8:1 photographs
beautifully and cannot be read by a person on a laptop outdoors. Every trap in
§2 ships looking correct.

---

## 1. The contrast audit

Run this before calling any screen done. It reads the tokens **through the
browser** and checks every rendered text node against its actual background, so
it catches inherited colours and inverted bands that a token-table review can't.

```js
// Playwright MCP, per route, at 1440px. Anything in `fails` is a bug.
const lin = c => c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
const lum = rgb => {
  const [r, g, b] = rgb.match(/\d+(\.\d+)?/g).slice(0, 3).map(n => lin(n / 255));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const ratio = (a, b) => {
  const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
};
// Walk up until we hit a non-transparent background — the element's own is
// usually `rgba(0,0,0,0)`, and comparing against that reports pure black.
const groundOf = el => {
  for (let n = el; n; n = n.parentElement) {
    const bg = getComputedStyle(n).backgroundColor;
    if (bg && !/rgba?\([^)]*,\s*0\)$/.test(bg) && bg !== 'transparent') return bg;
  }
  return 'rgb(255, 255, 255)';
};

const fails = [];
document.querySelectorAll('body *').forEach(el => {
  const text = [...el.childNodes].filter(n => n.nodeType === 3)
    .map(n => n.textContent.trim()).join('');
  if (!text) return;
  const cs = getComputedStyle(el);
  if (cs.visibility === 'hidden' || cs.opacity === '0') return;
  const size = parseFloat(cs.fontSize);
  const weight = parseInt(cs.fontWeight, 10);
  // WCAG "large text": >=24px, or >=18.66px at weight 700+.
  const large = size >= 24 || (size >= 18.66 && weight >= 700);
  const need = large ? 3.0 : 4.5;
  const got = ratio(cs.color, groundOf(el));
  if (got < need) fails.push({
    text: text.slice(0, 40),
    got: +got.toFixed(2),
    need,
    size,
    cls: typeof el.className === 'string' ? el.className : el.tagName,
  });
});
return fails;
```

Scroll to the bottom and wait before sampling, or unrevealed sections report
`opacity: 0` and get skipped. Run it again inside any `.r2-invert` band — the
tokens are different there and a component that passes on paper can fail on the
dark ground.

### The reference numbers

Every value in `assets/tokens.css` was computed, not chosen by eye. Worst-case
ratio against the four grounds:

| Foreground | paper | canvas | linen | inset |
|---|---|---|---|---|
| `--r2-ink` | 17.39 | 15.66 | 14.69 | 13.11 |
| `--r2-body` | 7.54 | 6.79 | 6.37 | 5.68 |
| `--r2-muted` | 5.70 | 5.14 | 4.82 | **4.30** |
| `--r2-faint` | **3.02** | **2.72** | **2.55** | **2.28** |
| `--r2-accent` | **4.00** | **3.60** | **3.38** | **3.01** |
| brand `#1E9CF1` (dark-band only) | **2.79** | **2.51** | **2.36** | **2.10** |
| `--r2-accent-text` | 6.42 | 5.78 | 5.42 | 4.84 |
| `--r2-positive` | 6.12 | 5.51 | 5.17 | 4.61 |
| `--r2-caution` | 6.66 | 6.00 | 5.63 | 5.02 |
| `--r2-critical` | 6.37 | 5.74 | 5.38 | 4.80 |
| `--r2-info` | 7.31 | 6.58 | 6.18 | 5.51 |

Bold = fails AA for body text. Those aren't mistakes; they're the constraints
the rules encode. Two rows deserve reading carefully:

- **`--r2-accent` is bold across the row on purpose.** It is a *mark* token
  measured against the 3.0 non-text floor, which it clears on all four grounds
  — but only just, at 3.01 on `--r2-inset`. It is never text, so failing the
  4.5 body-text bar is not a defect. If it ever appears on a character, that IS
  the bug; `--r2-accent-text` is the token for that.
- **The brand `#1E9CF1` fails everything on light**, including the 3.0 non-text
  floor, on all four grounds. That is why the light accent is darkened to
  `#1580C6` and why the raw brand value appears only inside `.r2-invert`. See
  §2.3a.

Against white — relevant only for text sitting on a filled control:
`--r2-action` 18.50 · `--r2-accent-solid` 5.13 · `--r2-positive` 6.51 ·
`--r2-caution` 7.09 · `--r2-critical` 6.78 · `--r2-info` 7.77. And in the other
direction, `--r2-ink` on `--r2-accent` is 4.35 (see §2.3).

---

## 2. The six traps

### 2.1 Porting a dark system's muted body colour

The single most common failure in this genre, and the one most likely to arrive
by way of a "just invert it" instinct.

In a dark system, body copy sits at a mid-grey against a white headline, and the
contrast between the two is doing real compositional work. Invert that literally
and you get mid-grey on white — which measures somewhere around 3.5–4.4:1 and
fails. The page still looks tasteful. Nobody notices until someone tries to read
it in daylight.

**The rule:** body copy is `--r2-body` (`#4A515B`, 5.68:1 at worst).
`--r2-muted` (`#5C636D`) is for *secondary* copy and metadata, and it holds on
three of the four grounds — paper 5.70, canvas 5.14, linen 4.82. It fails only
on `--r2-inset` (4.30), where you use `--r2-body`.

This differs from `riley-design`, whose muted failed on *two* grounds. If you
have "paper and canvas only" in your head, that's the ancestor's rule.

`--r2-faint` is never text. Not for timestamps, not for placeholder copy, not
for "it's only a caption". Disabled controls, icon strokes, decorative rules.

### 2.2 The accent as text

`--r2-accent` on `--r2-paper` is **4.00:1**, and the brand `#1E9CF1` is
**2.79:1**. Both fail AA at every text size. This is not a quirk of this
particular blue — any hue saturated enough to read as a brand colour lands in
the 2–4:1 band against a light ground, which is why so many otherwise careful
sites have inaccessible links.

**The rule:** every accent-coloured **character** uses `--r2-accent-text`
(`#0B5E99`, 4.84:1 at worst). `--r2-accent` is a mark token and nothing else —
at 4.00 on the brightest ground it is *close* enough to AA to look fine in a
screenshot and still fail, which is the worst place on the scale to be.

Colour is also not an affordance on its own. An inline prose link needs an
underline (`.r2-link-inline` has one); a link that's just coloured text is
invisible to anyone who can't distinguish the hue.

### 2.3 White text on an accent fill

`#FFFFFF` on `--r2-accent` is **4.26:1** — it clears the 3.0 large-text bar and
fails the 4.5 body-text bar, which is exactly the wrong side of the line for a
button label. On the raw brand `#1E9CF1` it is 2.97:1 and hopeless.

Darkening the fill until white passes lands around `#1272B4`
(`--r2-accent-solid`, 5.13:1), which stops reading as the brand blue and starts
competing with `--r2-action` for the same meaning. That's a dead end.

**The rule:** the button is `--r2-action`. The accent sits beside it as a text
link. Both the measured palette and all three visual references arrive at this
independently, which is a good sign it's correct rather than merely convenient.

If you genuinely need a filled accent control — a small toggle, a tag — put
`--r2-ink` on `--r2-accent` (**4.35:1**), not white. It clears AA, but with
almost no margin, so keep it to short labels at `--r2-sm` or larger and never
to a paragraph. Inside `.r2-invert` the same pairing is 6.24:1, because the
accent brightens there — so a dark-band toggle that looks comfortable is not
evidence the light one is.

### 2.3a Why the accent is not the brand blue — and swaps on inversion

The trap specific to this palette, and invisible to a contrast checker aimed at
text.

WCAG 1.4.11 asks 3.0:1 of any non-text object that carries meaning — a live
dot, a 2px active-tab rule, an icon stroke, a chart line, a connector, a focus
ring. The brand `#1E9CF1` against these grounds:

| Ground | brand `#1E9CF1` | `--r2-accent` `#1580C6` |
|---|---|---|
| `--r2-paper` | 2.79 | 4.00 |
| `--r2-canvas` | 2.51 | 3.60 |
| `--r2-linen` | 2.36 | 3.38 |
| `--r2-inset` | 2.10 | **3.01** |

The brand value fails on all four. `#1580C6` is the same hue carried down until
it holds, and it is what `--r2-accent` resolves to on light. They read as the
same blue at a glance, which is the point.

**It reverses on dark.** Against the inverted grounds `#1580C6` measures 3.36
and fails as text, while `#1E9CF1` clears AA at 4.82 — so `.r2-invert`
brightens `--r2-accent` back to the brand value. The accent is native to DARK
here and darkened for light, which is the inverse of the ancestor system.

**The practical consequence: never hardcode either hex.** A literal `#1580C6`
looks correct across the whole page and then goes muddy in exactly one band; a
literal `#1E9CF1` looks correct in the footer and is invisible everywhere else.
Both failures are localised to one section, which is what makes them survive
review. Read the token.

To test: scale a screenshot to 25% and look for marks that vanish, then repeat
inside the inverted band.

### 2.4 The invisible hairline

`--r2-line` against each ground:

| Ground | Ratio |
|---|---|
| `--r2-paper` | 1.34 |
| `--r2-canvas` | 1.21 |
| `--r2-linen` | 1.14 |
| `--r2-inset` | **1.01** |

At 1.01:1 the border does not render at all — it is not "faint", it is absent.
This is worse than the ancestor's 1.05 because the ground ladder sits lower and
a hairline has less room above `--r2-inset` before it stops being a hairline and
starts being text. A bordered card sitting on the same tier as its ground has,
visually, no border — so the card has no edge, so the layout has no structure,
and the fix people reach for is a shadow, which breaks rule 7 and turns the page
generic.

**The rule (rule 3):** every element sits at least one tier from its ground.
Paper card on linen. Linen panel inside a paper card. Inset well inside a linen
panel. `.r2-well` deliberately ships with *no* border for exactly this reason —
the tier step does the work a border can't.

### 2.5 Warm shadows on a neutral ground

The ancestor's §2.5 inverted, and the single likeliest thing to survive a port
from `riley-design` — because `rgba(61, 48, 36, 0.10)` contains no `--rl-`
prefix, a find-and-replace across token names leaves it completely untouched.

A warm-brown shadow over `#ECECEC` tints the ground at the shadow's edge. One
card looks fine. Twelve cards produce a page where every card is ringed in a
faint beige halo and the neutral ground reads muddy — rule 2 broken from the
direction nobody is watching.

**The rule:** shadows are keyed to `--r2-ink`. `--r2-lift` and `--r2-lift-panel`
use `rgba(15, 20, 26, …)`. Inside `.r2-invert` they go to true black, because on
a dark ground any tint at all reads as a smudge.

**Grep for it specifically:** `rg 'rgba\(61, ?48, ?36'`

### 2.6 Translucent surfaces, and the one thing the §1 audit cannot see

The audit in §1 finds an element's ground by walking up the tree to the first
non-transparent `background-color`. On a `.r2-blurred` panel that walk stops at
`--r2-scrim` — `rgba(247, 248, 248, 0.78)` — and computes a ratio against it as
though it were opaque. **It is not.** The real background is the scrim
composited over whatever happens to be scrolled behind the panel at that
moment, which the audit never looks at and which changes as the user scrolls.

So a blurred panel can pass the audit and still be unreadable, and unlike every
other trap in this file it will pass *repeatably* — there is no scroll position
at which the script reports the truth.

The fix is to make the guarantee hold at every backdrop rather than to measure
one. `--r2-ink` over the 0.78 scrim measures **10.28:1 even when the content
behind is pure black**, and 12.58:1 over mid-grey. That is the whole reason the
alpha is 0.78 and not the 0.6 that looks nicer:

| Scrim alpha | `--r2-ink` over black | over mid-grey |
|---|---|---|
| 0.60 | 6.16 | 9.41 |
| **0.78** | **10.28** | **12.58** |
| 0.90 | 13.85 | 15.07 |

The inverted scrim is symmetrical: `--r2-ink` over `rgba(20, 26, 33, 0.78)`
on pure white content is 7.97:1.

Three rules follow, and none of them is optional:

- **Text on a translucent surface is `--r2-ink` only.** `--r2-body`'s 5.68
  worst-ground figure assumes an opaque ground; over a 0.78 scrim on black
  content it lands at **4.45** — a fail, and by a margin small enough that it
  will look completely fine.
- **Never drop the scrim below 0.6**, however good the blur looks. Below that
  the guarantee is gone and nothing in the toolchain will tell you.
- **Always ship the `@supports not (backdrop-filter: blur(1px))` fallback to an
  opaque ground.** Without blur, a translucent panel shows sharp text directly
  behind sharp text — far worse than the blurred version, and invisible to you
  if your own browser supports the filter.

Same reasoning applies to `--r2-scrim-media` over a photograph: check the
*rendered* result visually at both widths, because the script will confidently
report the scrim.

---

## 3. Glare, and why the bands exist

A 1440×900 viewport filled edge-to-edge with `#FFFFFF` at typical laptop
brightness is roughly as luminous as a lightbulb pointed at the reader. It is
genuinely fatiguing over a long scroll, and it flattens the page — with no tonal
variation, every section reads at the same distance.

This is the real reason `--r2-canvas` is the *default* ground and `--r2-paper`
is reserved for card faces and one of two alternating bands. Pure white is a
material in this system, not the substrate.

Practical consequences:

- **Never stack two identical bands.** Two `--r2-band-paper` sections in a row
  produce a 256px void where a boundary should be. Alternate.
- **A long-form section takes `--r2-canvas` or `--r2-linen`,** never paper. Text
  at length on pure white is the worst case for both glare and measure.
- **A dark band every 4–6 sections** resets the eye. That's the functional
  argument for inversion, separate from the compositional one.

---

## 4. Keeping it neutral — and keeping it on the ladder

This system has a harder job than its ancestor, and it's worth being honest
about why. Riley could be defended by *hue*: anything warm belonged, anything
cool didn't, and the eye caught a violation instantly. Riley 2's grounds sit
close to every default grey ramp in existence, so a stray `bg-gray-100` is
*nearly* right — which means it will never be caught by looking. It has to be
caught by grepping.

Two distinct failures, and the second is the dangerous one.

**Failure 1 — a warm value ported from Riley.** Loud, easy to spot, easy to
grep:

```bash
rg -i '#faf9f7|#f4f1eb|#ebe6dd|#e7e1d7|#d6cec0|#1a1714|#57514a|#776e64|#8c8175' --glob '!*.md'
rg -i '#f05a28|#ae3d12|#c43f15|#fdf0ea|#e8551f' --glob '!*.md'
rg 'rgba\(61, ?48, ?36|rgba\(240, ?90, ?40'
rg '\b(bg|text|border)-(stone|amber|orange)-\d{2,3}\b'
```

**Failure 2 — an off-ladder neutral.** `#F5F5F5` beside `--r2-paper` `#F7F8F8`
is a 1.02:1 difference: invisible in isolation, and it quietly creates a fifth
ground tier the one-step rule knows nothing about. Nested surfaces then stop
stepping cleanly and the page goes flat for no locatable reason.

```bash
rg '\b(bg|text|border)-(gray|slate|zinc|neutral)-\d{2,3}\b'
rg -i '#f9fafb|#f3f4f6|#e5e7eb|#d1d5db|#9ca3af|#6b7280|#374151|#1f2937|#111827' --glob '!*.md'
```

Any hit in either list is rule 2 broken. `zinc` and `neutral` are the tempting
ones here — true greys, they look correct beside these tokens, still off-ladder.

**The ancestor's eyeball test does not transfer.** Riley's was "drop a `#F9FAFB`
swatch beside a `#FAF9F7` region and look for the seam." At this palette's
spacing there is no visible seam to find, which is exactly why the grep isn't
optional. For a visual check, use the §1 script to dump every distinct
`background-color` on the page and assert the set has **at most five** members —
the four grounds plus `#FFFFFF` on buttons. A sixth is an off-ladder neutral,
and it names itself.

---

## 5. Inversion mechanics

`.r2-invert` remaps the same token names to dark values. Components don't know
they're inverted — that's the whole point, and it's what stops the system
growing a parallel set of `--dark` variants.

Three things that break it:

**Any component that reads a raw value instead of a token.** A
`style={{ color: '#4A515B' }}` stays dark-on-dark inside an inverted band. This
is the practical enforcement mechanism for rule 1 — a hardcoded colour doesn't
just violate a policy, it visibly breaks in the footer.

**A nested `.r2-invert`.** The inner one re-applies already-inverted values, so
nothing changes and the intent silently fails. Inversion is not a toggle.

**`--r2-faint` still fails.** It's 2.50:1 at worst on dark grounds — same
category as light, same rule: never text.

Inside an inverted band, `--r2-accent-text` remaps to `#FF7A4D` (5.79:1 at
worst). This is the one place the accent gets to be bright, because on a dark
ground it finally clears AA. Don't take that as licence to use more of it.

---

## 6. Border or shadow?

| The element… | Gets |
|---|---|
| sits flat in a grid | `--r2-line`, no shadow |
| is a panel inside a card | one tier step, `--r2-line` |
| is the deepest well | one tier step, **no border** |
| floats over a photo or another card | `--r2-lift` |
| is the active thumb of a control | `--r2-lift` |
| floats over the page — modal, popover | `--r2-lift-panel` |
| is a hero product surface | `--r2-lift-panel` |
| is chosen or selected | `--r2-line-ink`, no shadow |

If you can't name what an element floats above, it doesn't float.

---

## 7. Images on a light ground

Everything about scrimming inverts, and the instinct carried over from a dark
system produces the wrong result.

- **A dark image punches a hole in a light page.** On dark grounds an image
  blends; here it becomes the heaviest object on screen whether or not it's the
  subject. Either commit to it as the focal point, or lighten and desaturate it
  until it recedes.
- **Scrims go light, not dark.** To place text over an image here you lighten
  the image (a white or `--r2-paper` scrim at 60–80%) and use `--r2-ink`. A
  dark scrim plus white text is a dark-theme move and it will read as a foreign
  object dropped into the page.
- **Give every image a hairline and a radius.** A full-bleed photo with a hard
  edge against the ground looks unfinished; `--r2-line` at `--r2-r-lg` makes it
  a considered object. This is the opposite of the dark-system instinct, where
  a border on an image reads as a frame nobody asked for.
- **Contrast-check text over any image** with the §1 script after the image
  loads, not before. The script walks up to the nearest non-transparent
  background and will report the scrim, not the photograph — so check the
  *rendered* result visually as well, at both viewport widths.

See `references/media.md` for what should fill a visual area in the first place,
and `references/higgsfield.md` for briefing one that doesn't exist yet.
