---
name: competitor-content-scan
description: Scan what competitors publish on their websites, blogs, resource libraries, YouTube channels and social pages, log it, and build a competitor content scan report (Word and Markdown). Counts themes, formats, offers and funnel stage per competitor, shows what is new since the last scan, and lists questions about where the brand could stand out. Public pages only, read-only, in the user's own visible browser. Use when someone wants to know what competitors are writing or posting, wants a competitor content report, or wants to refresh one.
---

# Competitor content scan

Part of step 3 (Content). You look at competitors' public content the way a person would, log each item, and the Python tool counts it and builds the report. You never invent an item, a number or a reason. You never copy full articles.

## Say this to the user first
- This reads public pages only. It never logs in, never gets past a login, a paywall or a form, and never sends, likes, follows or comments.
- Websites can limit automated visits in their terms. Pages are read slowly in the user's own visible browser, a few at a time, like a person would. LinkedIn bans automated viewing in its terms, so for LinkedIn pages use only what the user pastes, or read a page in their visible window at very low volume after they say yes.
- Get a yes before you start. If they say no, ask them to paste titles and links into the log themselves.

## Hard limits
- **Visible window only.** The user's own browser. No hidden tabs, no fast scripts.
- **Volume.** At most 5 competitors and 12 items per competitor per run. Wait 8 seconds between pages. Open one page at a time.
- **Stop at any block.** A CAPTCHA, a "verify it's you" screen, a login request or a rate-limit message means stop and tell the user. Do not retry that day.
- **Public only.** Skip anything that asks for a login, an email address or a form. For a gated item, log the title, the offer and that it needs a form, and nothing from behind the form.
- **No people.** Do not log the names of private individuals. For an employee's post, log "employee post" and the topic.

## Where to look
For each competitor in the brand profile:
1. **Website and blog:** the home page, the blog index, the resource library, the news page. If the competitor has a feed or sitemap, `python3 -m contentstrategy collect <config.json>` is gentler than browsing.
2. **YouTube:** the official channel's latest videos (titles, dates, view counts if shown).
3. **Webinars and events:** the events page.
4. **Social:** the company's public LinkedIn, X, Facebook or Instagram page, under the rules above.

## What to log
One row per item in `competitor-log.csv` (the columns are in `sample-data/competitors/content-log.csv`):
`date_seen, competitor, channel, item_type, headline, summary, url, format, offer, cta, gated, theme, funnel_stage, notes`

- **headline:** the short headline as shown, 200 characters at most.
- **summary:** one or two sentences in **your own words**, 300 characters at most. Never paste the article's text.
- **channel:** one of `website, blog, resource-library, youtube, linkedin-organic, x-organic, facebook-organic, instagram-organic, podcast, webinar, newsletter, press-release, other`.
- **offer and cta:** what the page asks the reader to do ("Download the report", "Request a quote"), exactly as shown. Leave blank if there is none.
- **gated:** `yes` if a form is needed, `no` if not, blank if unsure.
- **theme, funnel_stage:** leave blank. The tool fills them from the brand profile and the funnel rules. Fill them only when you are sure.
- **url:** the address of the item itself, so the user can open it.

## Build the report
1. `python3 -m contentstrategy scan --observations competitor-log.csv --brand <brand-profile.json> --inventory <content-inventory.csv> --previous <last-scan.csv> --out output/competitor-content-scan`
2. If it prints FAIL lines, fix the log and run it again. The tool writes nothing until the log is clean.
3. Show the user the Word file (`.docx`). Read it with them: which themes the competitors push, what is new, where the brand is thin.
4. Add judgment only from what the report shows. Say which counts are small. Never say a competitor's content "works" or "performs", because no public source has results.
5. Keep the log. Next time, pass it as `--previous` so the report shows what is new.

## Never
- Invent an item, a date, a statistic or a quote.
- Say why a competitor chose a topic.
- Put spend, traffic or ranking numbers in the log. Public pages do not have them.
- Name the user's employer or a client in the log or the report.
