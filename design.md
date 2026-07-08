# UI/UX Design Specification
## AI-Powered Mood-Based Movie Recommendation Engine

**Team:** Muhammad Abdullah Shafique (BSAI-24060) · Hamza Zeeshan (BSAI-24022)  
**Design Version:** 1.0  
**Aesthetic Direction:** Dark Cinema — Refined editorial luxury. Think Letterboxd meets A24 film aesthetic. Deep blacks, warm amber accents, grain textures, serif headlines, and a sense of permanence and taste.

---

## Design System

### Color Palette

```
--color-bg-base:       #0A0A0B    /* Near-black canvas — the cinema dark */
--color-bg-surface:    #111113    /* Card and panel surfaces */
--color-bg-elevated:   #1A1A1E    /* Modals, dropdowns, raised elements */
--color-bg-border:     #242428    /* Subtle dividers */

--color-accent-amber:  #E8A838    /* Primary action — warm cinema gold */
--color-accent-amber-dim: #C48B1F /* Hover states, pressed */
--color-accent-red:    #C0392B    /* Like/heart button, destructive actions */
--color-accent-green:  #27AE60    /* Success states */

--color-text-primary:  #F0EDE8    /* Warm off-white — headlines and key text */
--color-text-secondary:#A09A90    /* Body copy, metadata */
--color-text-muted:    #5C5752    /* Timestamps, placeholders */
--color-text-inverse:  #0A0A0B    /* Text on amber buttons */

--color-gradient-hero: linear-gradient(180deg, transparent 0%, #0A0A0B 85%)
--color-gradient-card: linear-gradient(180deg, transparent 40%, rgba(10,10,11,0.95) 100%)
```

### Typography

```
/* Display / Headings — Editorial serif with personality */
font-family: 'DM Serif Display', Georgia, serif;
/* Used for: page titles, movie titles, hero text */

/* UI / Body — Clean geometric sans */
font-family: 'DM Sans', system-ui, sans-serif;
/* Used for: labels, body copy, navigation, buttons */

/* Mono — Data and scores */
font-family: 'JetBrains Mono', 'Courier New', monospace;
/* Used for: ratings, percentages, emotion scores */

/* Google Fonts import string: */
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,300&family=JetBrains+Mono:wght@400;500&display=swap');
```

### Spacing Scale

```
--space-1:  4px
--space-2:  8px
--space-3:  12px
--space-4:  16px
--space-5:  24px
--space-6:  32px
--space-7:  48px
--space-8:  64px
--space-9:  96px
--space-10: 128px
```

### Border Radius

```
--radius-sm:  4px    /* Chips, tags */
--radius-md:  8px    /* Cards, inputs */
--radius-lg:  16px   /* Modals, large panels */
--radius-xl:  24px   /* Mood player overlay */
--radius-full: 9999px /* Pills, avatars */
```

### Shadows

```
--shadow-card:   0 4px 24px rgba(0, 0, 0, 0.6);
--shadow-modal:  0 24px 80px rgba(0, 0, 0, 0.85);
--shadow-amber:  0 0 24px rgba(232, 168, 56, 0.25);
--shadow-poster: 0 8px 32px rgba(0, 0, 0, 0.7);
```

### Grain Texture Overlay

Apply a subtle film-grain noise overlay across all screens using a pseudo-element:
```css
body::before {
  content: '';
  position: fixed;
  inset: 0;
  background-image: url("data:image/svg+xml,..."); /* SVG noise */
  opacity: 0.035;
  pointer-events: none;
  z-index: 9999;
}
```

### Transition Defaults

```
--transition-fast:   150ms cubic-bezier(0.4, 0, 0.2, 1)
--transition-base:   250ms cubic-bezier(0.4, 0, 0.2, 1)
--transition-slow:   400ms cubic-bezier(0.4, 0, 0.2, 1)
--transition-spring: 500ms cubic-bezier(0.34, 1.56, 0.64, 1)
```

---

## Screen 1 — Landing / Authentication Gate

**Route:** `/`  
**Purpose:** First impression. Unauthenticated users land here and are invited to sign up or log in.

### Layout

```
┌────────────────────────────────────────────────────────────────┐
│  [FULLSCREEN BACKGROUND]                                       │
│  — Cinematic still from a classic film, blurred and darkened   │
│  — Grain texture overlay on top                                │
│  — Deep vignette from all four edges                           │
│                                                                │
│                                                                │
│         ┌──────────────────────────────────────┐              │
│         │   🎬  CINÉMOOD                        │              │
│         │   ─────────────────────────────────  │              │
│         │   Discover films that feel like       │              │
│         │   exactly what you need right now.    │              │
│         │                                       │              │
│         │   [ Enter with Google  ]  ← outlined  │              │
│         │   [ Create Account     ]  ← amber fill│              │
│         │   [ Sign In            ]  ← ghost     │              │
│         │                                       │              │
│         │   ─────────────────────────────────  │              │
│         │   "Cinema is a mirror by which we     │              │
│         │    often see ourselves." — Wim Wenders │              │
│         └──────────────────────────────────────┘              │
│                                                                │
│  [Bottom] Faint scrolling marquee of movie titles             │
└────────────────────────────────────────────────────────────────┘
```

### Visual Details

- **Background:** A carefully chosen cinematic still (Blade Runner, In the Mood for Love, or similar) with `backdrop-filter: blur(3px)` and a `brightness(0.35)` filter. The image cycles through 3–4 stills with a 6-second crossfade transition.
- **Glassmorphism card:** The auth card uses `background: rgba(17, 17, 19, 0.85)` with `backdrop-filter: blur(20px)` and a `1px solid rgba(255,255,255,0.06)` border. Subtle amber glow on the top edge: `box-shadow: 0 -1px 0 rgba(232, 168, 56, 0.3)`.
- **Logo:** "CINÉMOOD" in DM Serif Display, ~40px, warm off-white. A small clapperboard emoji or custom SVG icon to the left.
- **Tagline:** DM Sans Light, 16px, `--color-text-secondary`. Two lines max.
- **Marquee footer:** Film titles scroll left continuously, `opacity: 0.15`, all caps, DM Sans 11px with 40px letter-spacing. Pauses on hover.

### Buttons

| Button | Style |
|--------|-------|
| Create Account | `background: --color-accent-amber`, `color: --color-text-inverse`, `font-weight: 600`, rounded-full, 48px height |
| Sign In | `border: 1px solid rgba(232,168,56,0.4)`, transparent background, amber text |
| Enter with Google | `border: 1px solid --color-bg-border`, transparent, white text, Google SVG icon left |

### Micro-interactions

- Buttons scale to `scale(0.97)` on press with a spring bounce back.
- Background image has a very slow `scale(1.05)` Ken Burns effect applied over 15 seconds.
- Card fades in and slides up 20px on page load with `animation-delay: 300ms`.

---

## Screen 2 — Sign Up Page

**Route:** `/register`  
**Purpose:** New user onboarding. Minimal, focused, no distractions.

### Layout

```
┌────────────────────────────────────────────────────────────────┐
│  ← Back                              CINÉMOOD                  │
│  ─────────────────────────────────────────────────────────    │
│                                                                │
│          Create your account                                   │
│          Your taste. Your mood. Your cinema.                   │
│                                                                │
│          ┌────────────────────────────────────┐               │
│          │  Username                          │               │
│          │  ┌──────────────────────────────┐  │               │
│          │  │ @username                    │  │               │
│          │  └──────────────────────────────┘  │               │
│          │                                    │               │
│          │  Email Address                     │               │
│          │  ┌──────────────────────────────┐  │               │
│          │  │ you@email.com                │  │               │
│          │  └──────────────────────────────┘  │               │
│          │                                    │               │
│          │  Password                          │               │
│          │  ┌──────────────────────────────┐  │               │
│          │  │ ••••••••••••    [👁]          │  │               │
│          │  └──────────────────────────────┘  │               │
│          │                                    │               │
│          │  [ Create Account → ]              │               │
│          │                                    │               │
│          │  Already have an account? Sign in  │               │
│          └────────────────────────────────────┘               │
│                                                                │
│  [Left half background: tall movie poster collage, blurred]    │
└────────────────────────────────────────────────────────────────┘
```

### Layout Details

- **Split layout on desktop:** Left half shows a blurred, darkened collage of ~12 movie posters in a masonry-style grid. Right half is the form on `--color-bg-base`.
- **Mobile:** Full width, no poster collage. Just the form with the grain background.
- **Form container:** Max-width 400px, centered on the right panel. No card border — the form floats on the dark background.

### Input Field Style

```
border: 1px solid --color-bg-border
background: --color-bg-surface
border-radius: --radius-md
height: 52px
padding: 0 16px
font-family: DM Sans
font-size: 15px
color: --color-text-primary
placeholder color: --color-text-muted

:focus state:
  border-color: --color-accent-amber
  box-shadow: 0 0 0 3px rgba(232, 168, 56, 0.15)
  outline: none

:error state:
  border-color: #E74C3C
  box-shadow: 0 0 0 3px rgba(231, 76, 60, 0.15)
```

### Validation States

- Inline error messages appear below each field in DM Sans 12px, `color: #E74C3C`.
- Success checkmark (✓) appears inside the field on the right when the field is valid, in `--color-accent-green`.
- Submit button is disabled and dimmed to `opacity: 0.5` until all fields are valid.

### Password Strength Indicator

Below the password field, a thin 4-segment bar shows strength:
- 1 segment lit (red): Weak
- 2 segments (orange): Fair
- 3 segments (amber): Good
- 4 segments (green): Strong

---

## Screen 3 — Sign In Page

**Route:** `/login`

### Layout

```
┌────────────────────────────────────────────────────────────────┐
│  ← Back                              CINÉMOOD                  │
│                                                                │
│          Welcome back.                                         │
│          The lights are dimming.                               │
│                                                                │
│          ┌────────────────────────────────────┐               │
│          │  Email Address                     │               │
│          │  ┌──────────────────────────────┐  │               │
│          │  │ you@email.com                │  │               │
│          │  └──────────────────────────────┘  │               │
│          │                                    │               │
│          │  Password                          │               │
│          │  ┌──────────────────────────────┐  │               │
│          │  │ ••••••••••        [👁]        │  │               │
│          │  └──────────────────────────────┘  │               │
│          │                              Forgot?│              │
│          │                                    │               │
│          │  [ Sign In → ]                     │               │
│          │                                    │               │
│          │  ─── or ───                        │               │
│          │                                    │               │
│          │  [ Continue with Google ]          │               │
│          │                                    │               │
│          │  New here? Create an account       │               │
│          └────────────────────────────────────┘               │
└────────────────────────────────────────────────────────────────┘
```

### Details

- Same split-panel layout as Register.
- "Welcome back." in DM Serif Display, 36px — the italic version. Cinematic and personal.
- "The lights are dimming." in DM Sans Light, 16px, muted — evocative subtitle.
- Error state: A full-width error banner above the submit button with a red-left-border and the message "Invalid email or password."
- Loading state on submit: Button text replaced with a 3-dot pulsing loader in amber. Button width stays the same (no layout shift).

---

## Screen 4 — Main Dashboard (Home)

**Route:** `/`  (authenticated)  
**Purpose:** The Letterboxd-style cinema browsing experience. The spiritual home of the app.

### Global Navigation Bar

```
┌────────────────────────────────────────────────────────────────┐
│  CINÉMOOD          Home  Discover  Reels  Profile    [🎭 Mood] │
│  ──────────────────────────────────────────────────────────── │
```

- **Height:** 64px
- **Background:** `--color-bg-base` with `border-bottom: 1px solid --color-bg-border`. Sticky, `backdrop-filter: blur(8px)` when scrolled.
- **Logo:** "CINÉMOOD" DM Serif Display, 20px, amber colored.
- **Nav links:** DM Sans 14px, medium weight. Active state has amber underline (2px, rounded).
- **Mood Matcher button:** The hero CTA in the navbar. Amber filled, 40px height, rounded-full. Label: "🎭 Mood Matcher". Has a very subtle pulse animation to draw attention — a soft amber glow radiates outward every 4 seconds.

### Hero Section

```
┌────────────────────────────────────────────────────────────────┐
│  [HERO — Full width, 520px tall]                               │
│  Background: Featured movie backdrop, darkened                  │
│  Gradient overlay: transparent → --color-bg-base (bottom 40%) │
│                                                                │
│   ┌─────────────────────────────────────┐                      │
│   │  FEATURED TONIGHT                   │                      │
│   │                                     │                      │
│   │  Dune: Part Two                     │ ← DM Serif Display  │
│   │  2024 · Sci-Fi · Adventure          │                      │
│   │                                     │                      │
│   │  ★ 8.2  │  2h 46m  │  PG-13        │                      │
│   │                                     │                      │
│   │  "A mythic journey of power,        │                      │
│   │  prophecy and betrayal..."          │                      │
│   │                                     │                      │
│   │  [ ▶ Watch Trailer ]  [ + Watchlist]│                      │
│   └─────────────────────────────────────┘                      │
└────────────────────────────────────────────────────────────────┘
```

- Featured movie rotates every 10 seconds with a crossfade transition.
- Previous/next chevrons at the edges for manual browsing.
- Backdrop fills the full width — always darkened with the gradient so the text stays legible.
- Rating badge: `★ 8.2` in JetBrains Mono, amber colored.

### Section: Trending This Week

```
┌────────────────────────────────────────────────────────────────┐
│  Trending This Week                       See all →            │
│                                                                │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐ │
│  │poster│  │poster│  │poster│  │poster│  │poster│  │poster│ │
│  │      │  │      │  │      │  │      │  │      │  │      │ │
│  │  01  │  │  02  │  │  03  │  │  04  │  │  05  │  │  06  │ │
│  │──────│  │──────│  │──────│  │──────│  │──────│  │──────│ │
│  │Title │  │Title │  │Title │  │Title │  │Title │  │Title │ │
│  │★ 7.9 │  │★ 8.1 │  │★ 7.4 │  │★ 8.8 │  │★ 7.2 │  │★ 6.9 │ │
│  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘ │
└────────────────────────────────────────────────────────────────┘
```

### Movie Card Component

This is the atomic unit of the dashboard. Used everywhere.

```
┌─────────────────┐
│                 │  ← aspect-ratio: 2/3 (standard poster ratio)
│   [POSTER IMG]  │  ← object-fit: cover
│                 │
│  ┌───────────┐  │  ← hover overlay: slides up from bottom
│  │ ♥  + List │  │    background: gradient black
│  │           │  │
│  │ Movie Title│  │
│  │ Year · ★ Rating│
│  └───────────┘  │
└─────────────────┘
```

**Default state:**
- Poster image fills the card.
- A small `rank badge` (e.g. "01") in the top-left corner: `--color-bg-surface` pill, JetBrains Mono 11px.
- Bottom: movie title (DM Sans 13px, off-white) and rating (JetBrains Mono 12px, amber) sit below the poster, outside the card.

**Hover state (200ms ease):**
- Poster scales to `scale(1.03)`.
- An overlay slides up from the bottom (80px height) showing ♥ (like) and + (watchlist) icon buttons.
- A thin amber border appears on the left edge of the card.
- `box-shadow: --shadow-poster` deepens.

**Dimensions:**
- Width: ~160px (adjusts in grid)
- Horizontal scrollable row on dashboard
- Padding between cards: 12px

### Section: Recommended for You (Graph DB)

This section specifically showcases graph-based recommendations. It has a distinct visual treatment to differentiate it from standard trending content.

```
┌────────────────────────────────────────────────────────────────┐
│  ✦ Curated for You                        How this works →    │
│  Based on your taste graph                                     │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  [Wide card — landscape format, 320px wide]              │ │
│  │                                                          │ │
│  │  [Backdrop image, darkened]                              │ │
│  │                                                          │ │
│  │  Drama · 2022        ★ 8.4                               │ │
│  │  The Banshees of Inisherin                               │ │
│  │  "Because you share taste with..."     → Detail          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  [Horizontally scrollable row of wide cards]                   │
└────────────────────────────────────────────────────────────────┘
```

- **Wide card format:** 320×180px landscape ratio instead of portrait poster ratio. Uses the movie's backdrop image instead of poster.
- **Accent stripe:** A 3px amber stripe on the left edge of each card.
- **"✦ Curated for You" label:** Uses the ✦ symbol in amber — a recurring motif for AI/graph-powered content throughout the app.
- **"How this works →" link:** Opens a small tooltip/popover explaining "We map your liked movies to a graph of genres, actors, and directors to surface films you've never heard of but will love."

### Section: Browse by Mood

```
┌────────────────────────────────────────────────────────────────┐
│  Browse by Mood                                                │
│                                                                │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐     │
│  │  😄    │ │  😢    │ │  😤    │ │  😱    │ │  😌    │     │
│  │  Joy   │ │  Sad   │ │ Angry  │ │  Fear  │ │  Chill │     │
│  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘     │
└────────────────────────────────────────────────────────────────┘
```

- **Mood chips:** 80px × 96px pill-shaped cards. Each has a large emoji, a mood label in DM Sans 12px, and a distinct muted background color (e.g. Joy = `rgba(232, 168, 56, 0.08)`, Sad = `rgba(52, 152, 219, 0.08)`, Angry = `rgba(192, 57, 43, 0.08)`).
- Clicking a mood chip bypasses the text input and immediately fires a mood analysis with a preset keyword, launching the Mood Player.

### Section: Recently Reviewed (Community)

```
┌────────────────────────────────────────────────────────────────┐
│  From the Community                                            │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  [avatar] username  ·  ★★★★½  ·  2h ago                 │ │
│  │  "Oppenheimer is a film that demands to be seen in IMAX.  │ │
│  │  Nolan at his most ambitious and most restrained..."      │ │
│  │                                                          │ │
│  │  [Oppenheimer poster thumbnail]   ♥ 24    💬 8           │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
```

- Review cards have a left-border stripe matching the star rating color (amber gradient from 1–5 stars).
- Avatars are 32px circles with `border: 2px solid --color-bg-border`.
- Star ratings use half-stars rendered as SVG.

---

## Screen 5 — Mood Analyzer (NLP Screen)

**Trigger:** Clicking "🎭 Mood Matcher" in the navbar  
**Type:** Full-screen modal overlay

### Layout

```
┌────────────────────────────────────────────────────────────────┐
│  [BACKDROP: blurred, darkened version of current dashboard]    │
│                                                                │
│         ┌──────────────────────────────────────────┐          │
│         │                              [✕ Close]   │          │
│         │   How are you feeling right now?         │          │
│         │                                          │          │
│         │   ┌──────────────────────────────────┐   │          │
│         │   │                                  │   │          │
│         │   │  Type anything — what you just   │   │          │
│         │   │  experienced, how your day went, │   │          │
│         │   │  how your mind feels...          │   │          │
│         │   │                                  │   │          │
│         │   └──────────────────────────────────┘   │          │
│         │   0 / 500                                 │          │
│         │                                          │          │
│         │   ── or pick a mood ──                   │          │
│         │                                          │          │
│         │   😄 Joy  😢 Sad  😤 Anger  😱 Fear  😌 Chill      │
│         │                                          │          │
│         │   [ ✦ Find My Vibe ]                     │          │
│         └──────────────────────────────────────────┘          │
└────────────────────────────────────────────────────────────────┘
```

### Visual Details

- **Modal dimensions:** Max 580px wide, auto height. Centered both axes with `position: fixed`.
- **Modal background:** `rgba(10, 10, 11, 0.92)` with `backdrop-filter: blur(24px)`. Border: `1px solid rgba(255,255,255,0.07)`. Rounded: `--radius-xl`.
- **Headline:** "How are you feeling right now?" — DM Serif Display Italic, 28px, off-white.
- **Textarea:**
  - Min-height: 140px
  - Background: `--color-bg-surface`
  - Border: `1px solid --color-bg-border`
  - On focus: amber glow border
  - Font: DM Sans 15px, line-height 1.6
  - Placeholder text is written in a personal, intimate tone — not generic.
- **Character counter:** Bottom-right of textarea. JetBrains Mono 11px, muted. Turns amber at 400, red at 490.
- **Quick mood chips:** Same design as on the dashboard. Clicking one pre-fills a generic phrase in the textarea and auto-submits.
- **Submit button:** Full width, amber, 52px tall. Icon: ✦ (the AI motif). Text: "Find My Vibe".

### Loading State (After Submit)

The modal content morphs into a loading view — it does not close or flash:

```
┌──────────────────────────────────────────────────────────────┐
│                                                              │
│              [Animated waveform or film-strip]               │
│                                                              │
│         Analyzing your mood...                               │
│                                                              │
│         Reading emotional markers                  ✓         │
│         Mapping to cinema landscape               ...        │
│         Querying recommendation graph            ...         │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

- Three-step checklist with animated checkmarks appearing one by one (staggered 800ms each).
- Animated element: a horizontal waveform of 20 bars that oscillate up and down in amber, suggesting audio/emotional analysis.
- This entire state should last 2–3 seconds before the Mood Player slides in.

### Result Transition

Once the API returns, the modal does not close. Instead:
1. The loading view fades out (200ms).
2. A result banner appears briefly (1 second):
   - "Detected: **Stress** (87% confidence) → Comedy & Lighthearted picks"
   - Emotion label in amber, confidence score in JetBrains Mono.
3. The modal expands smoothly into the full-screen Mood Player (see Screen 6).

---

## Screen 6 — Mood Player (Reels / Trailer Feed)

**Type:** Full-screen overlay that replaced the Mood Input Modal  
**Purpose:** TikTok-style vertical swipeable trailer feed.

### Layout

```
┌────────────────────────────────────────────────────────────────┐
│  [FULLSCREEN — 100vh × 100vw]                                  │
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  [TOP BAR — semi-transparent]                           │  │
│  │  ✕ Close     ✦ Stress → Comedy Picks    1 / 15         │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │                                                         │  │
│  │                  [YouTube iframe]                       │  │
│  │               autoplay · muted                          │  │
│  │               16:9 aspect ratio                         │  │
│  │               centered vertically                       │  │
│  │                                                         │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                │
│  ┌──────────────────┐         ┌───────────────────────────┐   │
│  │  [Movie Info]    │         │  [Action Sidebar]         │   │
│  │  Superbad        │         │                           │   │
│  │  2007 · Comedy   │         │  ♥  Like                  │   │
│  │  ★ 7.6           │         │  134                      │   │
│  │                  │         │                           │   │
│  │  "Two co-depend- │         │  + Add to List            │   │
│  │  ent high school │         │                           │   │
│  │  seniors..."     │         │  → Movie Page             │   │
│  │                  │         │                           │   │
│  │  [Go to Page →]  │         │  ↕ Scroll for next        │   │
│  └──────────────────┘         └───────────────────────────┘   │
│                                                                │
│  [BOTTOM] Progress bar: ████████░░░░░░░░  3 of 15             │
└────────────────────────────────────────────────────────────────┘
```

### Visual Details

- **Background:** `--color-bg-base` (solid black). The iframe is the only content — it should feel like a cinema screen.
- **Top bar:** 56px tall, `background: linear-gradient(180deg, rgba(10,10,11,0.9) 0%, transparent 100%)`. Fades out after 3 seconds of inactivity and reappears on any touch/mouse movement.
- **Progress indicator:** "1 / 15" in JetBrains Mono, muted. Counts up as the user swipes.
- **Emotion badge:** "✦ Stress → Comedy Picks" in the top bar. Amber ✦ icon + muted text. A visual reminder of what mood triggered this feed.

### Like Button

- **Icon:** A heart (♥) SVG. Default state: hollow outline, muted color.
- **Liked state:** Filled red (`--color-accent-red`) with a pop animation — it scales to `scale(1.4)` then bounces back to `scale(1.0)` with spring easing. A burst of 6–8 small hearts explodes outward (CSS keyframe animation). The count increments with a roll-up number animation.
- **Hover:** Scales to `scale(1.1)`, icon turns amber.

### Action Sidebar (Right)

```
┌──────────┐
│   ♥      │  ← heart icon, 32px
│  134     │  ← like count, JetBrains Mono 11px
│          │
│   +      │  ← plus icon for watchlist
│  List    │  ← label
│          │
│   →      │  ← arrow icon for detail page
│  Details │  ← label
│          │
│   ↕      │  ← swipe indicator icon (animated bob)
│  Next    │  ← label
└──────────┘
```

- All sidebar buttons are 48×48px touch targets.
- Labels are DM Sans 10px, all-caps, `--color-text-muted`.
- Icons are 24px SVGs, off-white.

### Scroll / Swipe Behavior

- **Desktop:** Mouse scroll wheel advances to the next trailer. Scroll up goes back.
- **Mobile:** Touch swipe up/down.
- **Snap behavior:** CSS `scroll-snap-type: y mandatory` on the container. Each slide has `scroll-snap-align: start`. The snap is instant — no easing delay.
- **Transition:** When snapping to the next slide, the new trailer fades in over 200ms. The old trailer fades out simultaneously. There is NO loading screen because of the 3-video prefetch buffer.

### End of Feed State

When the user reaches the last buffered trailer:

```
┌──────────────────────────────────────────────────────┐
│                                                      │
│         [Amber spinning ring loader]                 │
│                                                      │
│         Loading more picks...                        │
│                                                      │
└──────────────────────────────────────────────────────┘
```

- The loader is an amber ring that spins. Centered on the screen.
- This state should last less than 1 second if the prefetch worked correctly.

### Fallback State (API Timeout)

```
┌──────────────────────────────────────────────────────┐
│                                                      │
│     🤖  AI is taking a short break.                  │
│                                                      │
│     Here are some relaxing picks                     │
│     while it rests.                                  │
│                                                      │
│     [ View Picks ]                                   │
│                                                      │
└──────────────────────────────────────────────────────┘
```

---

## Screen 7 — Movie Detail Page

**Route:** `/movies/:id`  
**Purpose:** Full movie profile — the Letterboxd-style detail view.

### Layout

```
┌────────────────────────────────────────────────────────────────┐
│  [HERO — Full width, 400px]                                    │
│  Movie backdrop image, darkened                                │
│  Gradient to base color at bottom                              │
│                                                                │
│  ← Back to Dashboard                                           │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│  ┌──────────────┐   Movie Title                               │
│  │              │   2024 · Drama · Thriller · 2h 12m          │
│  │  [Poster]    │                                             │
│  │  160×240px   │   ★★★★☆  8.4 / 10   (142,000 ratings)     │
│  │              │                                             │
│  │              │   PG-13 · English · Denis Villeneuve        │
│  └──────────────┘                                             │
│                         [ ▶ Watch Trailer ]  [ ♥ Like ]       │
│                         [ + Watchlist      ]  [ Share  ]       │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Synopsis                                                      │
│  ─────────────────────────────────────────────────            │
│  Full movie overview text from TMDB. DM Sans 15px,            │
│  line-height 1.7, --color-text-secondary. Max 3 lines         │
│  with "Read more" toggle.                                      │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Cast                                                          │
│  ─────────────────────────────────────────────────            │
│                                                                │
│  [Photo]  [Photo]  [Photo]  [Photo]  [Photo]  [Photo]         │
│  Actor 1  Actor 2  Actor 3  Actor 4  Actor 5  Actor 6         │
│  Role     Role     Role     Role     Role     Role            │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Trailer                                                       │
│  ─────────────────────────────────────────────────            │
│  [YouTube iframe — 16:9 — rounded-lg — full width]            │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

### Visual Details

- **Poster:** Has `box-shadow: --shadow-poster`. Overlaps the hero backdrop — it sits with its top ~60px inside the hero area, floating over the gradient. Rounded corners `--radius-md`.
- **Title:** DM Serif Display, 32px, off-white. Overflows to two lines if needed.
- **Metadata row:** DM Sans 13px, `--color-text-muted`, separated by `·` middle dots.
- **Star rating:** Five SVG star icons filled/half-filled in amber. Numeric rating in JetBrains Mono 18px next to them.
- **Action buttons:** Outlined style (not filled). Icon on left, text on right. Border `--color-bg-border`. Hover: border becomes amber.

### Cast Grid

- Each cast member: 72px circle photo with `border: 2px solid --color-bg-border`.
- Actor name: DM Sans 12px, off-white.
- Character name: DM Sans 11px, muted italic.
- Horizontally scrollable row on mobile. Wrapping grid on desktop (up to 6 per row).
- Placeholder: gray circle with actor initials if no photo is available from TMDB.

---

## Screen 8 — Profile Page

**Route:** `/profile`  
**Purpose:** Personal cinema log — liked movies, watchlist, mood history, and account info.

### Layout

```
┌────────────────────────────────────────────────────────────────┐
│  [PROFILE HEADER — dark panel, full width]                     │
│                                                                │
│  ┌──────┐   username                                          │
│  │      │   Member since March 2024                           │
│  │Avatar│                                                      │
│  │  72px│   42 Liked  ·  18 Watchlist  ·  12 Mood Sessions   │
│  └──────┘                                                      │
│           [ Edit Profile ]                                     │
│                                                                │
├─── Liked Movies ──── Watchlist ──── Mood History ─────────────┤
│    (Tab navigation)                                            │
└────────────────────────────────────────────────────────────────┘
```

### Tab 1 — Liked Movies

```
┌────────────────────────────────────────────────────────────────┐
│  Liked Movies                                    42 films      │
│                                                                │
│  [Movie poster grid — same MovieCard component]                │
│  [Responsive: 3 columns mobile, 6 columns desktop]             │
│                                                                │
│  [Empty state if no liked movies:]                             │
│                                                                │
│         🎬                                                     │
│         No liked movies yet.                                   │
│         Start watching in Mood Reels                           │
│         and hit ♥ on anything you love.                        │
│         [ Open Mood Matcher ]                                  │
└────────────────────────────────────────────────────────────────┘
```

- Movie cards here show the ♥ (already liked) filled in red in the top-right corner.
- Hovering shows an option to remove from liked.

### Tab 2 — Watchlist

Same grid layout as Liked Movies but with:
- A bookmark icon (🔖) in the top-right corner of each card instead of a heart.
- A "Remove" option on hover.
- Empty state: "Your watchlist is empty. Add movies from the dashboard or detail pages."

### Tab 3 — Mood History

```
┌────────────────────────────────────────────────────────────────┐
│  Mood Sessions                               12 sessions       │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  😤 Anger → Thriller picks           2 days ago          │ │
│  │  "I'm so done with everything today"                     │ │
│  │  Watched: The Dark Knight, Se7en, Gone Girl              │ │
│  │  [3 small poster thumbnails]                    → Replay  │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  😢 Sadness → Feel-Good picks        5 days ago          │ │
│  │  "Failed my quiz and I feel terrible"                    │ │
│  │  Watched: Paddington 2, About Time, La La Land           │ │
│  │  [3 small poster thumbnails]                    → Replay  │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
```

- Each session card shows the emotion emoji, emotion label, detected mood tag, timestamp, original input text (truncated to 80 chars with "..."), and up to 3 poster thumbnails of movies from that session.
- **"→ Replay" button:** Re-runs the same mood analysis and opens the Mood Player again with a fresh batch of recommendations for that same mood — a delightful feature for repeat users.
- **Session card style:** `background: --color-bg-surface`, `border-left: 3px solid` with the emotion's accent color (anger = red, sadness = blue, joy = amber, etc.).

### Profile Header Details

- **Avatar:** 72px circle. Default: User's initials in DM Serif Display on a `--color-bg-elevated` background with an amber border. User can upload a custom photo.
- **Stats row:** "42 Liked · 18 Watchlist · 12 Mood Sessions". Each stat is a clickable link that switches to the relevant tab.
- **Edit Profile button:** Opens a small modal to update username and avatar. Ghost button style.

---

## Responsive Breakpoints

```
Mobile:   < 640px   — Single column, bottom nav bar, posters 2-across
Tablet:   640–1024px — Two column layouts where applicable
Desktop:  > 1024px  — Full sidebar + multi-column grids
```

### Mobile-Specific Adaptations

- The global top navbar collapses. Instead, a bottom tab bar (64px tall) with 5 icons: Home, Discover, Reels (amber, centered and slightly raised), Profile, Search.
- The "Mood Matcher" becomes the center tab in the bottom bar — amber colored, slightly elevated with a pill shape, acting as a permanent CTA.
- Movie grids: 2 columns on mobile, 3 on tablet, 6 on desktop.
- Mood Player fullscreen — no sidebar. Action buttons move to a bottom row with icons and labels.
- Hero section on dashboard: 280px tall on mobile instead of 520px.

---

## Iconography

Use [Lucide Icons](https://lucide.dev/) throughout — they are clean, consistent, and available as React components.

| Action | Icon |
|--------|------|
| Like | `Heart` |
| Watchlist | `Bookmark` |
| Profile | `User` |
| Home | `Home` |
| Search | `Search` |
| Mood Matcher | `Sparkles` |
| Play Trailer | `Play` |
| Close modal | `X` |
| Settings | `Settings` |
| Back | `ChevronLeft` |
| Next trailer | `ChevronDown` |
| Share | `Share2` |
| Reels / Discover | `Clapperboard` |

---

## Animation Inventory

| Animation | Trigger | Duration | Easing |
|-----------|---------|----------|--------|
| Page load fade-in | Route change | 300ms | ease-out |
| Card hover scale | Mouse enter | 200ms | ease |
| Modal open | Button click | 350ms | spring |
| Modal close | ✕ or backdrop | 250ms | ease-in |
| Like button burst | Click | 500ms | spring |
| Mood Player snap | Scroll/swipe | instant | CSS snap |
| Trailer fade | Snap complete | 200ms | ease |
| Hero crossfade | 10s interval | 800ms | ease |
| Checklist tick | Staggered 800ms | 300ms | ease |
| Emotion badge slide | API response | 400ms | spring |
| Navbar glass blur | On scroll > 80px | 200ms | ease |

---

## Empty States

All empty states follow the same pattern:
- A large relevant icon (80px, `--color-text-muted` opacity 0.3).
- A short headline in DM Serif Display, 20px.
- A one-line explanation in DM Sans 14px, muted.
- A single amber CTA button.

---

## Loading Skeletons

All data-fetching areas (movie grids, detail pages, cast rows) show skeleton loaders instead of spinners. Skeletons match the exact dimensions of the content they replace, animated with a `shimmer` keyframe (`background-position` sweep from left to right in 1.5s loops). Skeleton base color: `--color-bg-elevated`. Shimmer highlight: `rgba(255,255,255,0.04)`.

---

*End of Design Specification*  
*Total Screens: 8 (Landing, Sign Up, Sign In, Dashboard, Mood NLP, Mood Player, Movie Detail, Profile)*
