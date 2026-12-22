# The glossary block in brand.md

`brand.md` is owned by **brand-voice**; this skill owns only its `## Glossary` section and adds register notes to the `languages:` list in the front matter. If `brand.md` doesn't exist, create it with just the front matter `languages:` list and this section, and suggest **brand-voice** for the rest.

Keep the glossary short: only terms where a choice was made. Add the date of each change to the `## Changes` list in `brand.md`.

## Format

```markdown
## Glossary

### Never translate
| Term | Notes |
|---|---|
| Sharma Dental Care | Brand name. In Devanagari text write it in Roman letters, or as शर्मा डेंटल केअर only on print signage |
| SmileCare Plan | Product name; keep in Roman letters in all languages |

### Preferred terms
| Concept | en | mr | hi | hi-Latn (Hinglish) | Notes |
|---|---|---|---|---|---|
| appointment | appointment | अपॉइंटमेंट | अपॉइंटमेंट | appointment | Patients say the English word; don't use "नियोजित भेट" |
| treatment | treatment | उपचार | इलाज | ilaaj | Hindi: इलाज, not चिकित्सा (too formal) |
| clinic | clinic | क्लिनिक | क्लिनिक | clinic | |

### Avoid
| Term | Language | Why | Use instead |
|---|---|---|---|
| painless / वेदनारहित | all | Health claim we can't guarantee | "with less discomfort" / "कमी त्रासात" |

### Romanised spellings (Hinglish and other Latin-script text)
| Use | Not | Notes |
|---|---|---|
| hai | he, h | |
| mein | me, main | "me" reads as English |
| aap / aapka | ap, apka | |
| ilaaj | ilaj, elaj | Keep one spelling everywhere |

### Formats per language
| Tag | Numerals | Currency | Date | Phone |
|---|---|---|---|---|
| mr-IN | Western digits (0-9) | ₹4,999 | 22 डिसेंबर 2026 | +91 98xxx xxxxx |
| ar-AE | Western digits in digital ads; check client's practice | AED 499 (or the new dirham sign if fonts support it) | 22 ديسمبر 2026 | +971 x xxx xxxx |
```

The rows above illustrate the format; fill them from the client's decisions, never from these examples.

## Front matter register notes

Add or update one entry per language in `brand.md` front matter:

```yaml
languages:
  - code: hi-Latn+en
    register: "aap"; Hinglish in Roman script for Instagram and WhatsApp; English for service names
    channels: [instagram, whatsapp]
  - code: hi
    register: "aap"; everyday Hindi in Devanagari, not shuddh; print and web
    channels: [web, print]
```

## Rules

- One decision per term per language. If two spellings are in use, pick one and record it.
- Record the reason in a few words, so a later writer doesn't undo it.
- Customer words (from `audience.md`, reviews, WhatsApp chats) beat dictionary words.
- Brand and product names follow the owner's choice; ask before transliterating them.
