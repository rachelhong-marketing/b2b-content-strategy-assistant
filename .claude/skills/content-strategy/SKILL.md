---
name: content-strategy-assistant
description: B2B content strategy from topic to published piece. Finds topics inside a campaign theme (audience questions, trade news, competitor activity, keyword data), ranks them by funnel stage (top, middle, bottom), turns a chosen idea into a writing brief, helps write the piece in the brand voice, and checks it for answer engine optimization (AEO) and generative engine optimization (GEO) so search features and AI tools can quote and cite it. Use when someone wants blog or ebook topics, a content brainstorm, a competitor content check, SEO gaps, a draft written, a draft checked for AI search, or the email, LinkedIn ad, Google search ad and social copy that promotes a finished piece.
---

# Content Strategy Assistant

Step 3 of the B2B Campaign Toolkit. It comes after the campaign assistant (theme, plan, core brief) and before the GEO audit (step 4) and paid media. You do the thinking and the writing in the brand's voice. The Python tool in this repo does the counting and the checking.

## Funnel stages (spell these out for the user)
- **Top of funnel (TOFU):** the reader is learning about a problem.
- **Middle of funnel (MOFU):** the reader is comparing options or approaches.
- **Bottom of funnel (BOFU):** the reader is close to choosing and needs proof or a next step.

## Part 1: Find topics

1. **Read the brand profile** (`sample-data/brand/brand-profile.json` is the template). Fill the `campaign` block from the campaign assistant's core brief (name, theme, audience, pillars, which themes it covers). If there is no campaign yet, say so and suggest running step 2 first; the tool still works without one. If the user has brand material, help draft the profile and show it for approval.
2. **Gather data. Never log in to anything, never bypass a paywall, never copy full articles.**
   - Trade publications and competitors: feeds and sitemaps. `python3 -m contentstrategy collect <config.json>` downloads them slowly and obeys robots.txt. Ask the user first, and tell them to check each site's terms.
   - Reddit, LinkedIn, Quora, G2: the user exports or pastes posts into a CSV (source, title, text, url, date, engagement). Only titles and short excerpts are used.
   - Keywords: the user exports from Google Ads Keyword Planner, Semrush and Google Trends. Use the numbers exactly as exported.
   - Past performance: the user exports their published pieces from their analytics tool into `content/content-performance.csv` (`url, title, stage, publish_date, visits, conversions, promotion_spend, channel`). Ask which number counts as a conversion at each stage (downloads, leads or marketing qualified leads). Without this file, past performance is left out of the scores, and you must say so.
3. **Run it:** `python3 -m contentstrategy mine --data <folder> --out output/topic-brief.md`
4. **Add judgment.** Read the brief. Each idea shows its score parts (campaign relevance, past performance, search demand, ranking ease, audience signal, trend and freshness, competitor gap) and what was left out. Explain a score from those parts, never from a hunch. Flag ideas whose past performance came from only a few pieces or from promoted pieces. For the top themes, link them to the campaign pillars and write one angle per funnel stage in the brand's voice. Flag ideas that conflict with the brand's tone, product claims or legal rules. Say which ideas are weak signals (one source type, or no keyword data), and which sit outside the campaign theme.
5. **Check it:** `python3 -m contentstrategy check output/topic-brief.md --brand <brand-profile.json>`

## Part 2: Write one piece

1. The user picks an idea. **Outline it:** `python3 -m contentstrategy outline --data <folder> --idea "<text>" --out-dir output/drafts`
2. **Fill every [MISSING] slot.** Rules for the draft:
   - Open with a direct answer of 20 to 70 words. Answer the question before anything else.
   - Use question headings. Start each section with a 15 to 70 word answer, then the detail.
   - Include a FAQ with at least 3 questions, each answered in 80 words or fewer.
   - Name and link at least 2 outside sources. Add one original element only the user can supply (their data, a customer example, a decision rule). Ask for it. Never invent a number, quote or customer.
   - Use a list or table where it helps. Use a real author name and real dates.
   - Spell out every acronym on first use. Use the brand and product names the same way every time. Follow the brand voice and avoid list.
   - Delete the "Writer's notes" block before publishing.
3. **Check it:** `python3 -m contentstrategy aeo-check <draft> --brand <brand-profile.json> --as-of <today>`. Fix every FAIL. Look at every WARN and decide. Run it again.
4. **Structured data:** `python3 -m contentstrategy schema <draft> --brand <brand-profile.json> --out <draft>.schema.json`. Tell the user to paste it into the page inside a script tag of type application/ld+json, and to correct the page address if the guessed one is wrong.
5. Show the whole updated draft after any change, not only the changed part.

## Part 2b: Other formats (case study, long-form guide, short social post)

`python3 -m contentstrategy format <kind> --data <folder> ...` writes a brief, and `format-check <kind> <draft> --brand <brand-profile.json>` checks the finished draft. Fix every FAIL. Show the whole updated draft after any change.

- **case-study** `--source <customer-source.json>`: needs a real customer source file with the customer's permission, an approver and approval date, and every result with its source. If the user has none, say a case study cannot be drafted yet and ask for it. Never invent a customer, a quote or a number. Run `format-check case-study <draft> --brand <profile> --source <customer-source.json>` so every figure in Results is checked against the source.
- **guide** `--theme "<theme>"`: a chapter outline from the best-scoring ideas on that theme, in funnel order. Fill each chapter with a short answer first. Ask the user for one original element.
- **social** `--idea "<text>" --platform linkedin`: a brief with the platform's character limit. Write in a real person's voice; do not invent a source.

### Promote a finished piece (email, ads, social)

Use this after a piece is published or approved, to write the copy that gets it read. Campaign-level ads, landing pages and the campaign email sequence belong to the Campaign Assistant (step 2).

1. `python3 -m contentstrategy promote <asset.md> --brand <brand-profile.json> --url "<page address>" --channels email,linkedin-ad,google-search,social --out-dir output/promo --as-of <today>`. It writes `promo-brief.md` and a blank `promo-copy.csv`.
2. Read the brief with the user. Ask the questions it leaves open: is the piece gated, which dates, which channels (Google search ads only if keyword data shows demand for the question), and who posts the social copy.
3. Fill every `[MISSING]` row in `promo-copy.csv`: one piece of text per row, with 2 or 3 variants where the brief allows. Rules: lead with the reader's question or problem, one call to action, the same button words everywhere, and use only the facts in the brief. Never invent a number, a customer or a quotation. No false urgency: the piece has no deadline unless the user gives one.
4. `python3 -m contentstrategy promo-check output/promo/promo-copy.csv --asset <asset.md> --brand <brand-profile.json>`. Fix every FAIL. Look at every WARN. Show the whole updated copy file after any change.
5. Tracking links come from the Paid Media Planner's link builder (step 5), one per channel and variant.

## Part 3: Measure AI citations (monthly, manual)

- `python3 -m contentstrategy citation-sheet --data <folder>` adds the top buyer questions to `state/ai-citation-log.csv`, one row per AI tool.
- The user asks each question in each tool, then fills in `our_site_cited` (yes, mentioned, or no), `competitors_cited` and `date_tested`. Do not fill these in yourself and do not guess.
- `python3 -m contentstrategy citation-report --data <folder>` counts the results. Say plainly when there are too few tests to compare.

## Rules
- Every idea needs its evidence next to it: a link, or keyword data with its source. If something is missing, write [MISSING]. Never invent a volume, difficulty, ranking, citation or quote.
- AEO and GEO checks are common recommendations, not published rules. Never promise a ranking or a citation.
- Competitor activity is public information only. Do not copy their content. Use it to find gaps and angles.
- Scores compare ideas within one run. Do not present them as forecasts. Bottom-of-funnel searches are small by nature, so compare ideas within a funnel stage, not across stages.
- Keep the user's own tone rules (words to avoid, plain language). Sound human, not polished.

## Weekly agent
For a recurring run, use the `content-strategy-assistant` agent (`.claude/agents/content-strategy-assistant.md`) and `python3 -m contentstrategy weekly --data <folder>`. It saves a what-changed note, remembers the last run in `<folder>/state/`, hides ideas listed in `state/chosen-topics.csv`, and adds the citation tally when the log has results.
