---
version: alpha
name: Music Taste Map
description: A Leonardo.ai-inspired, nocturnal, cinematic design system for a swipe-based music taste discovery MVP.
designReferences:
  primary: "https://leonardo.ai/"
  notes: "Reference the cinematic dark canvas, luminous gradients, glassy creator-tool cards, and visual-gallery energy without copying brand assets or proprietary UI exactly."
colors:
  primary: "#17131F"
  secondary: "#625B71"
  tertiary: "#7C3AED"
  accent: "#F97316"
  electricCyan: "#22D3EE"
  neonViolet: "#A855F7"
  deepIndigo: "#0B0814"
  success: "#15803D"
  warning: "#D97706"
  danger: "#DC2626"
  background: "#FFFBF7"
  surface: "#FFFFFF"
  surfaceMuted: "#F4EFE7"
  border: "#E4D8C8"
  text: "#17131F"
  textMuted: "#625B71"
  inverseText: "#FFFFFF"
  darkBackground: "#100D16"
  darkSurface: "#1A1623"
  darkSurfaceMuted: "#261F33"
  darkBorder: "#3A3148"
  darkText: "#F9F4EF"
  darkTextMuted: "#C9BED6"
typography:
  display:
    fontFamily: Inter
    fontSize: 3.5rem
    fontWeight: 760
    lineHeight: 1.02
    letterSpacing: "-0.045em"
  h1:
    fontFamily: Inter
    fontSize: 2.5rem
    fontWeight: 740
    lineHeight: 1.08
    letterSpacing: "-0.035em"
  h2:
    fontFamily: Inter
    fontSize: 1.75rem
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.025em"
  h3:
    fontFamily: Inter
    fontSize: 1.25rem
    fontWeight: 680
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  body-lg:
    fontFamily: Inter
    fontSize: 1.125rem
    fontWeight: 450
    lineHeight: 1.65
  body-md:
    fontFamily: Inter
    fontSize: 1rem
    fontWeight: 450
    lineHeight: 1.6
  body-sm:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: 450
    lineHeight: 1.5
  label:
    fontFamily: Inter
    fontSize: 0.75rem
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.08em"
rounded:
  xs: 6px
  sm: 10px
  md: 16px
  lg: 24px
  xl: 32px
  pill: 999px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  2xl: 48px
  3xl: 72px
components:
  button-primary:
    backgroundColor: "{colors.tertiary}"
    textColor: "{colors.inverseText}"
    rounded: "{rounded.pill}"
    padding: 16px
  button-primary-hover:
    backgroundColor: "#6D28D9"
    textColor: "{colors.inverseText}"
    rounded: "{rounded.pill}"
    padding: 16px
  button-secondary:
    backgroundColor: "{colors.surfaceMuted}"
    textColor: "{colors.primary}"
    rounded: "{rounded.pill}"
    padding: 14px
  button-like:
    backgroundColor: "{colors.success}"
    textColor: "{colors.inverseText}"
    rounded: "{rounded.pill}"
    padding: 16px
  button-dislike:
    backgroundColor: "{colors.danger}"
    textColor: "{colors.inverseText}"
    rounded: "{rounded.pill}"
    padding: 16px
  card-default:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.text}"
    rounded: "{rounded.lg}"
    padding: 24px
  card-dark:
    backgroundColor: "{colors.darkSurface}"
    textColor: "{colors.darkText}"
    rounded: "{rounded.lg}"
    padding: 24px
  chip-keyword:
    backgroundColor: "#F3E8FF"
    textColor: "#4C1D95"
    rounded: "{rounded.pill}"
    padding: 8px
---

## Overview

Music Taste Map should feel like a late-night listening room: warm, focused, slightly magical, and easy to understand. The interface is playful enough for a swipe test but mature enough that the result feels trustworthy.

The design system prioritizes:

- **Clarity:** Ordinary listeners should understand what to do without learning music theory.
- **Tactility:** Cards, chips, and controls should feel swipeable and pressable.
- **Explainability:** Result screens must present traits, keywords, and map axes with calm hierarchy.
- **Mobile-first comfort:** The core test is one-handed and should avoid dense layouts.

Tone keywords: nocturnal, cinematic, premium, curious, expressive, grounded, beta-friendly.

## Primary Design Reference: Leonardo.ai

Use `https://leonardo.ai/` as the main visual reference for the web MVP, especially the landing page and result-sharing surfaces. The goal is **inspired by**, not a direct clone.

Adopt:

- **Cinematic dark-first hero:** deep near-black/indigo background, large confident headline, minimal chrome, and strong focal CTA.
- **Luminous gradients:** violet, cyan, and warm orange light blooms used behind cards or hero artwork, not as noisy full-page decoration.
- **Glassy creator-tool surfaces:** translucent cards, subtle borders, and soft blur for sample/result panels.
- **Gallery energy:** use album-art-like tiles, waveform panels, or abstract sound-texture thumbnails to make the music taste product feel visual and shareable.
- **Premium AI-product pacing:** short sections, bold visual modules, strong before/after/result moments.

Avoid:

- Copying Leonardo.ai branding, exact layouts, screenshots, icons, or proprietary assets.
- Generic “AI purple gradient” sameness; keep the music identity through waveform, listening-room, and taste-map metaphors.
- Over-decorating the test flow; the rating screen should remain focused and fast.

Practical translation for Music Taste Map:

- Landing page: Leonardo-like cinematic hero + animated/abstract music collage.
- Test page: dark glass music card with waveform/progress and clear rating actions.
- Results page: premium share card with gradient aura, taste-map visualization, and keyword chips.
- Feedback page/modal: simple glass panel, low friction, no dashboard density.

## Colors

The palette combines an ink-like aubergine base with a violet primary action and orange warmth.

- **Primary `#17131F`:** main text and high-contrast structural color.
- **Tertiary `#7C3AED`:** primary CTA, selected states, active progress, and taste-map emphasis.
- **Accent `#F97316`:** warmth, highlights, “love” accents, and moments of delight. Use sparingly.
- **Electric Cyan `#22D3EE`:** Leonardo-inspired luminous edge light, waveform glow, and secondary gradient stop.
- **Neon Violet `#A855F7`:** luminous violet glow for hero/result aura; keep `#7C3AED` as the stable CTA color.
- **Deep Indigo `#0B0814`:** darkest cinematic canvas for Leonardo-inspired landing/test sections.
- **Background `#FFFBF7`:** warm off-white for approachable supporting sections when needed.
- **Surface `#FFFFFF`:** cards and panels.
- **Surface Muted `#F4EFE7`:** secondary panels, section bands, and neutral buttons.
- **Dark Background `#100D16`:** immersive listening/test surfaces.
- **Dark Surface `#1A1623`:** audio card surface in the taste test.

Use dark mode by default for landing hero, active test, and shareable result hero. Use light/off-white sections only for longer explanatory content where readability matters.

## Typography

Use **Inter** as the default MVP font because it is neutral, readable, and already compatible with Next.js font loading. Headings should use tighter tracking to create a polished product feel. Body copy must stay conversational and avoid jargon.

Recommended hierarchy:

- `display`: landing hero only.
- `h1`: page titles and result headline.
- `h2`: result sections such as “선호하는 사운드 특성”.
- `h3`: card titles and smaller panels.
- `body-md`: default explanatory copy.
- `label`: progress labels, axis labels, and metadata; use uppercase only for English labels, not Korean UI copy.

## Layout

- Base page max width: `1120px` for landing/results.
- Test flow max width: `480px` so the music card remains focused and thumb-friendly.
- Use `24px` mobile page gutters and `32px–48px` desktop section spacing.
- Keep each test screen visually centered: progress at top, card in middle, actions near bottom.
- Result pages should use stacked sections on mobile and two-column panels on desktop.

## Elevation & Depth

Use depth subtly:

- Cards: soft shadow plus `1px` border, not heavy neumorphism.
- Active/swipe card: slightly stronger shadow to communicate drag affordance.
- Result map: flat chart with highlighted points; avoid decorative 3D.

Suggested CSS shadow tokens for implementation:

- `shadow-card`: `0 18px 60px rgba(23, 19, 31, 0.10)`
- `shadow-card-dark`: `0 24px 80px rgba(0, 0, 0, 0.35)`
- `shadow-focus`: `0 0 0 4px rgba(124, 58, 237, 0.20)`

## Shapes

- Rounded cards are part of the brand. Default card radius: `24px`.
- Primary and rating buttons should use pill shapes.
- Chips should use pill shapes and compact horizontal padding.
- Avoid sharp rectangular cards unless showing tabular/admin data.

## Components

### Primary CTA

Use `button-primary` for “음악 취향 테스트 시작하기”, “결과 보기”, and one main action per page. Do not place multiple primary CTAs in the same visual group.

### Rating Actions

The test flow has four possible actions:

- Dislike: danger red, clear but not punitive.
- Skip / Not sure: neutral muted surface.
- Like: green success.
- Love: orange accent or violet-orange gradient in implementation.

All rating actions must have text labels, not icon-only controls, for beta usability.

### Music Card

Music cards should show:

- neutral sample label, e.g. “Sample 12”
- play/pause control
- waveform or simple progress bar
- replay button
- short instruction text

Avoid showing genre labels during the test because labels may bias ratings.

### Taste Map

The map should be explanatory rather than scientific-looking. Label axes in plain language, for example:

- `차분함 ↔ 에너지`
- `어쿠스틱 ↔ 전자적`
- `몽환적 ↔ 선명함`

Highlight the user’s profile point with violet and annotate the top 2–3 traits.

### Keyword Chips

Keyword chips are core result affordances. Show Korean first, English second when paired:

- `몽환적인 신스팝 / dreamy synth pop`
- `따뜻한 lo-fi 질감 / warm lo-fi texture`

Chips should be copyable later, but MVP can start as static visual chips.

## Do's and Don'ts

Do:

- Keep copy friendly and concrete.
- Use warm whitespace and large touch targets.
- Explain why the result was generated.
- Make beta feedback feel lightweight.
- Preserve accessibility contrast for text and controls.

Don't:

- Overuse gradients or music-note decoration.
- Show technical feature scores without explanation.
- Make the result page feel like a dashboard for experts.
- Depend on color alone for like/dislike states.
- Use genre labels during the rating flow unless explicitly required later.
