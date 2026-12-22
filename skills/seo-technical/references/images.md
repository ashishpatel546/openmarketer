<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-images/SKILL.md. See CREDITS.md. -->
# Image SEO and performance checks

## Classify images before counting

Count alt-text gaps only on the right kind of image, or icons and tracking pixels will distort the ratio.

| Class | What it is | Rule |
|---|---|---|
| **Content** | product or article photos, images from content/product paths, large intrinsic size | needs descriptive alt (finding: content images missing alt) |
| **Control** | images that are a button or link, or inside one (`role="button"`/`"link"`, `tabindex="0"`, `onclick`, `usemap`) | needs a name (alt, `aria-label`, `aria-labelledby` or `title`); report separately as an accessibility finding. An icon inside a control that is already labelled is decorative only if it sets `alt=""` |
| **Decorative / UI** | `aria-hidden="true"`, `role="presentation"`/`"none"`, tracking pixels, icons, badges, sprites, graphics ≤ 48 px | should carry `alt=""`; unmarked ones are a separate **low** finding. Leave tracking pixels and explicit decoration out of the counts |

These size and URL rules are heuristics: a small meaningful image (a logo, for example) can look decorative. Check samples before dismissing.

## Alt text
- Describes the image ("Professional plumber repairing kitchen sink faucet"), not "image.jpg" or "photo".
- The topic appears only where natural; no stuffing ("plumber plumbing plumber services").
- About 10–125 characters.
- **Written in the page's language** (a Spanish page gets Spanish alt text).

## File size

| Image category | Target | Warning | Critical |
|---|---|---|---|
| Thumbnails | < 50 KB | > 100 KB | > 200 KB |
| Content images | < 100 KB | > 200 KB | > 500 KB |
| Hero / banner | < 200 KB | > 300 KB | > 700 KB |

## Format

| Format | Use |
|---|---|
| WebP | default recommendation |
| AVIF | best compression |
| JPEG | photo fallback |
| PNG | graphics with transparency |
| SVG | icons, logos, illustrations |

Global browser support (caniuse.com, checked 2026-09-28): AVIF about 95.4%, WebP about 96.8%. Re-check before quoting. JPEG XL is not enabled by default in Chrome; keep serving AVIF/WebP with a JPEG fallback.

**Judge the served format, not the URL extension.** Many sites serve WebP or AVIF from a `.jpg` URL when the browser asks (WordPress image plugins, Cloudflare Polish, image CDNs). Request the image with a browser `Accept` header and read what comes back:

```bash
curl -s -o /dev/null -D - -H 'Accept: image/avif,image/webp,image/*,*/*;q=0.8' https://example.com/photo.jpg \
  | grep -iE '^(content-type|content-length|vary):'
```

- Flag "wrong format" and size savings only from the served type and size. A `.jpg` served as `image/webp` is already optimised.
- If the request fails or returns HTML (hotlink protection, error page), report the format as **unverified**.
- For a lazy-loaded image, check the real source (`data-src`, `data-srcset`), not the placeholder in `src`.
- Never suggest a replacement URL (`photo.webp`) without confirming it returns 200.

<!-- phase6: script candidate: claude-seo/scripts/parse_html.py (--probe-images) -->

```html
<picture>
  <source srcset="image.avif" type="image/avif">
  <source srcset="image.webp" type="image/webp">
  <img src="image.jpg" alt="Descriptive alt text" width="800" height="600" loading="lazy" decoding="async">
</picture>
```

## Responsive images
`srcset` with several widths and a `sizes` that matches the layout.

## Lazy loading and priority
- `loading="lazy"` on below-the-fold images only. **Never lazy-load the hero/LCP image**: it directly hurts LCP.
- Add `fetchpriority="high"` to the hero/LCP image, and `decoding="async"` to non-LCP images.
- JavaScript lazy-loaders (`data-src`, `data-lazy-src`, `data-original`, classes `lazyload`/`lazy`, Perfmatters `data-perfmatters-src`, EWWW `data-ewww-src`) remove the native attribute on purpose. Report the method; don't flag "not lazy-loaded" when one is present.

## Layout shift (CLS)
Every `<img>` has `width` and `height`, or a CSS `aspect-ratio`. List images without dimensions.

## File names
Descriptive, lowercase, hyphenated: `blue-running-shoes.webp`, not `IMG_1234.jpg`. Non-Latin languages may use transliterated or native-script names; keep them consistent.

## CDN
Note whether images come from a CDN (separate host, CDN headers) and whether cache headers are set.

## Duplicates
Don't decide two images are duplicates by looking at them. Identical bytes at two URLs (same hash: `curl -s URL | shasum -a 256`) are duplicates: keep one URL. Images that only look alike are "similar", not identical.

## What matters for Google Images

| Factor | Impact | Where |
|---|---|---|
| Alt text | critical (ranking) | `<img alt>` |
| File name | high (ranking) | the file |
| Page context | high (ranking) | surrounding text |
| File size / speed | medium (via Core Web Vitals) | compression, format |
| IPTC Creator / Copyright | low (display only) | file metadata |
| EXIF camera data, IPTC keywords | none | — |

## Metadata and AI-generated images
- Google Images can show IPTC Creator, Credit Line and Copyright. Display only, not ranking. WebP has no native IPTC; use XMP.
- **Google Merchant Center requires** the IPTC `DigitalSourceType` value `trainedAlgorithmicMedia` on AI-generated product images (policy: https://support.google.com/merchants/answer/14743464). Other values: `compositeSynthetic`, `algorithmicMedia`, `compositeWithTrainedAlgorithmicMedia`, `digitalCapture`. AI-generated product titles and descriptions must also be labelled in the feed (see ecommerce-seo).
- **Licensable badge:** `ImageObject` with `license` and `acquireLicensePage` (see schema-markup), or IPTC Licensor URL / Web Statement of Rights.

If `exiftool` is installed and the user has the image files:

```bash
exiftool -IPTC:all -XMP:all image.jpg                         # read
exiftool -XMP-iptcExt:DigitalSourceType="https://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia" ai-product.jpg
cwebp -q 82 -metadata all input.jpg -o output.webp            # convert, keep metadata
```

Edit or convert the user's files only after they say yes.

## Output table

| Metric | Count |
|---|---|
| Total images / content images | |
| Content images missing alt | |
| Control images missing a name | |
| Decorative images missing `alt=""` (low) | |
| Oversized (> 200 KB) | |
| Wrong served format | |
| No dimensions | |
| Hero image lazy-loaded | |
| Exact duplicate groups | |

Then a list sorted by biggest size saving first: image, current size, served format, issues, estimated saving (label it an estimate).
