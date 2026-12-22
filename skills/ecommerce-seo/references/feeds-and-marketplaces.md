<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/shopify/REFERENCE.md (product feed); AgriciDaniel/claude-seo (MIT), skills/seo-ecommerce/SKILL.md (keyword gaps); coreyhaines31/marketingskills (MIT), skills/ai-seo/references/multilingual-and-commerce.md (AI shopping surfaces); with OpenMarketer marketplace notes. See CREDITS.md. -->
# Product feeds, marketplaces and AI shopping

## Google Merchant Center feed

Free listings in Google Shopping need a Merchant Center account and a feed (or automatic product data from the site). Feed validation happens in Merchant Center / the Merchant API, not in Search Console. The legacy Content API for Shopping sunsets 2026-08-18.

### Required attributes

| Attribute | Requirement | Tip |
|---|---|---|
| title | Max 150 chars | Brand + product + key attributes, important terms first |
| description | Max 5000 chars | Search terms used naturally, key features |
| link | Product URL | Must match the landing page exactly |
| image_link | Min 100×100 px | Clean background, no text overlay, high resolution |
| price | Matches the landing page | Add sale_price when on sale |
| availability | in_stock / out_of_stock / preorder | Sync at least daily |
| brand | Brand name | Required for most categories |
| gtin | UPC/EAN/ISBN | Required for branded products |
| condition | new / refurbished / used | Required |

### Recommended attributes
`product_type` (your own categories, up to 5 levels), `google_product_category`, `custom_label_0`-`4` (margin tier, best seller, season), `additional_image_link` (up to 10), `sale_price`, `shipping`, `tax`.

### Title formulas
```
Apparel:     [Brand] [Product Type] [Material] [Color] [Size]
Electronics: [Brand] [Product Line] [Model] [Key Spec] [Color]
Beauty:      [Brand] [Product Type] [Key Ingredient] [Size]
Home:        [Brand] [Product Type] [Material] [Dimensions] [Color]
```
Write titles in the language of the target country's feed; one feed per country and language.

### Meta (Facebook and Instagram) catalog
Required: title, description, image, price, availability, link, brand. Hosted stores usually sync it through a sales channel; fix data in the source so feeds don't drift apart.

## Organic vs Shopping gaps

| Gap | Meaning | Action |
|---|---|---|
| Organic only | Ranks organically, no Shopping presence | Set up or fix the Merchant Center feed for these products |
| Shopping only | Shopping visibility, weak organic | Create content (buying guides, comparison and category pages) |
| Both | Visible in both | Keep price and availability consistent, improve schema |
| Neither | Not visible | Low priority unless demand is high |

Free method: check Search Console queries and pages for organic, look at the Shopping tab and product results manually for a sample of keywords, and use the Merchant Center performance report if the user has one. Live Shopping and Amazon data at scale needs a paid API (optional, e.g. DataForSEO Merchant); state that results without it are samples.
<!-- phase6: script candidate: claude-seo/scripts/dataforseo_merchant.py -->

## Marketplaces

Many sellers get most sales from marketplaces, not their own site. Each has its own search engine and rules; **always check the seller's current marketplace guidelines** before recommending title formats, keyword fields or image rules, since they change.

| Region | Marketplaces |
|---|---|
| Global / US / Europe | Amazon, eBay, Etsy, Walmart (US), Zalando and Otto (Europe), Allegro (Poland), Bol (Netherlands, Belgium) |
| India | Amazon.in, Flipkart, Meesho, Myntra and Ajio (fashion), Nykaa (beauty), JioMart, IndiaMART (B2B) |
| Latin America | Mercado Libre, Amazon (Brazil, Mexico), Magalu, Americanas, Shopee Brazil |
| Southeast Asia | Shopee, Lazada, Tokopedia (Indonesia), Zalora (fashion) |
| Middle East / Africa | Amazon.ae and .sa, Noon, Jumia, Takealot |
| East Asia | Rakuten and Amazon.co.jp, Coupang (Korea), Tmall and JD (China) |

### Listing optimisation that applies on most marketplaces
- **Title:** follow the marketplace's own formula and length; lead with what shoppers type (brand, product type, key attribute), no keyword stuffing, no promotional words if banned.
- **Keyword fields** (backend search terms, tags): use synonyms, local-language and transliterated terms (e.g. Hindi or Hinglish terms on Flipkart and Meesho, Bahasa on Tokopedia), and don't repeat what's in the title if the platform says so.
- **Images:** the marketplace's main image rules (often a white background), plus in-use photos, size charts, and infographics where allowed.
- **Bullets and description:** benefits and specs shoppers compare; answer common questions from reviews and Q&A.
- **Price, delivery and stock:** sales velocity, conversion, delivery speed and seller rating drive most marketplace rankings; listing text alone can't fix poor ones.
- **Reviews:** only through the marketplace's own programmes; never incentivised or fake.
- **Attributes and category:** fill every attribute; wrong categories hide products from filters.
- Find keywords from the marketplace's own search autocomplete and the titles of top sellers; label demand as estimates.

## AI shopping surfaces

AI shopping features (ChatGPT Shopping, product results in Google AI Mode, Meta's Muse agent and similar) are worth investing in only for categories they actually show. In Profound's tests, product category was a stronger trigger for ChatGPT Shopping than purchase-intent wording: physical consumer products activated it far more often than software, services, travel or financial products (Profound, March 2026; observational, and OpenAI hasn't published the trigger rules). Verify current merchant and feed requirements in each platform's documentation.

Compare the feed, product page, structured data, merchant records and marketplace listings for conflicts (price, availability, shipping, returns). Fix wrong data before any editorial work. Never fabricate reviews, ratings, availability or discounts. Deeper AI visibility work: `ai-search`.

## Comparison tables (for AI answers and shoppers)

A side-by-side table of real specs (models, sizes, direct alternatives) on product or category pages is easier for shoppers and AI answers to use. Rules:
- **No invented values.** A value the source doesn't state is shown as "Unknown".
- **Every cell keeps its source** (the user's spec sheet row, or the competitor's own published page). Never fill a competitor's cell from memory.
- **Units are never converted**; mixed units are flagged, not normalised. Ask which decimal separator a sheet uses when it's ambiguous (1.000 vs 1,000).
- Any ItemList markup carries known values only.
<!-- phase6: script candidate: claude-seo/scripts/product_matrix.py -->
