# printfeed — brand kit

_"turn your feed into print"_ — the mark shows a digital feed (blue pixels) funneling into an open printed book. Vectorized from the winning concept; every asset below is exported from one SVG master so the logo is pixel-identical everywhere.

## Palette (from the mark)

| Token | Hex | Use |
| --- | --- | --- |
| beige | `#EFE6D7` | background |
| blue | `#00A6E9` | feed pixels (ocean) |
| navy | `#00182B` | ink — book + wordmark |
| fuchsia | `#E2006A` | book spine accent |
| cream | `#FFF4DA` | book pages (highlight) |

Mark source: `logo/mark.svg` — the supplied trace, cleaned by `clean-svg.mjs`: the pale-yellow tracing halo is removed and every fill is snapped to the palette above (navy / blue / fuchsia / cream). Regenerate with `node clean-svg.mjs && node build.mjs`. The cream keyline around the shapes is intentional (former halo, recolored) and reads as a sticker outline on white.

## Typeface

Wordmark: **Poppins SemiBold**, lowercase, letter-spacing −1.5 to −2 (tighter at large sizes). Tagline: Poppins Regular. Font + OFL license bundled in `fonts/`.

## Files

```
src/            hand-authored SVG masters (edit these)
logo/           mark + lockups as SVG and hi-res PNG (beige + transparent)
icons/          favicon-16/32/48, favicon.ico, apple-touch-180, icon-192/512, maskable-512
social/         avatar-400, square-lockup-1000, og-1200x630 (with tagline)
covers/         x 1500x500, linkedin 1584x396, youtube 2560x1440, facebook 1640x624
editorial/      illustrated hero banner (AI render — decorative, not the vector system)
fonts/          Poppins SemiBold + Regular + OFL license
_ai-comps/      original AI exploration renders (reference only)
build.mjs       regenerates the entire kit from src/*.svg
```

## Regenerate

```bash
node build.mjs      # needs sharp (uses apps/pdf-worker/node_modules/sharp) + Poppins installed
```

## Web `<head>` snippet

```html
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/icons/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/icons/apple-touch-icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:image" content="/social/og-1200x630.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
```
