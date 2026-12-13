---
asset: How do you spot duplicate records in your customer relationship management (CRM) system?
asset_type: article
funnel_stage: TOFU
audience: Data leader
campaign: 2026-Q3 Clean Customer Data
link: https://fernhill.example/blog/how-to-spot-duplicate-records
channels: email, linkedin-ad, google-search, social
---

# Promotion brief: How do you spot duplicate records in your customer relationship management (CRM) system?

## What the reader gets

- An article of about 558 words that answers: How do you spot duplicate records in your customer relationship management (CRM) system?
- The short answer: You spot duplicate records by matching on more than one field. Compare email, company domain and a cleaned-up name together, then review the near matches by hand. Exact-match reports catch only the easy cases. Most duplicates differ by a typo, a nickname or a company suffix, so they hide from simple
- Gated or free: [MISSING: is a form required to read it?]
- Suggested call to action: Read the article

Sections the reader will find (use these to say what is inside):

- What does a duplicate record look like?
- Why do duplicates cause wrong reports?
- How do you find them without buying a tool first?

## Facts you may use

Copy may use only what is below or in the asset itself. Do not round, add or imply anything else.

- In our made-up sample of 5,000 contacts, 1 in 9 had a twin that differed by one character.
- In our made-up sample, about 11 percent of contacts had a near twin.
- Source link in the asset: https://example.com/matching-guide
- Source link in the asset: https://example.com/survey-2026
- Source link in the asset: https://fernhill.example/blog/remove-duplicate-contacts

## Promotion sequence

| When | Channel | What it is |
|---|---|---|
| Publish day [CONFIRM date] | email | Announcement to subscribers and the target list |
| Publish day [CONFIRM date] | social | Organic post from a named person, not the company page only |
| Days 1 to 14 [CONFIRM date] | linkedin-ad | Sponsored content to the campaign audience, 2 or 3 variants to test |
| Days 1 to 14 [CONFIRM date] | google-search | Only if the keyword export shows search demand for the question the asset answers |
| Day 7 [CONFIRM date] | email | Reminder to people who did not open, with a different subject line |
| Day 14 [CONFIRM date] | social | A second post that leads with one number or finding from the asset |

## Copy slots

Fill the copy file `promo-copy.csv` (columns: channel, variant, field, text). Each row is one piece of text. Limits come from `rules/promo-limits.csv`.

| Channel | Field | Limit | How many |
|---|---|---|---|
| email | subject | 50 characters (recommended) | 1 to 3 |
| email | preheader | 100 characters (recommended) | 1 |
| email | body | 700 characters (recommended) | 1 |
| email | cta | 25 characters (recommended) | 1 |
| linkedin-ad | intro_text | 150 characters (recommended) | 1 to 3 |
| linkedin-ad | headline | 70 characters (recommended) | 1 to 3 |
| linkedin-ad | cta | 25 characters (recommended) | 1 |
| google-search | headline | 30 characters (hard) | 3 to 15 |
| google-search | description | 90 characters (hard) | 2 to 4 |
| social | body | 3000 characters (hard) | 1 to 3 |
| social | hook | 140 characters (recommended) | 1 to 3 |

## Rules for the copy

- Lead with the reader's question or problem, not the company.
- One call to action per piece, and the same words on the button and in the ad.
- Use only the facts above. Every number and every quotation must be in the asset.
- Words to avoid: best-in-class, world-class, revolutionary, game-changer, cutting-edge, seamless, synergy, leverage.
- No false urgency ("last chance", "act now") and no clickbait. The asset has no deadline unless you add one.
- Voice: Plain, confident, practical. Talk like a smart colleague, not a billboard.
- Tracking: use the paid media planner's link builder so each channel and variant has its own tracking link.

---

## Writer's notes (delete before sending)

Prepared as of 2026-12-13. Run `promo-check` on the filled copy file before anything goes out. Each piece still needs a person's review.
