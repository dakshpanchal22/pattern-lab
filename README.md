# Pattern Lab

A free tool that works out a company's email pattern from a handful of known contacts, then generates
the rest of the team. One page, no backend, no account, no API key. It runs entirely in the browser.

Live: https://dakshpanchal22.github.io/pattern-lab/

Built as the executed idea from a growth-hacking assessment: of five ranked growth ideas for a B2B
contact-data tool, this is the one that got taken from idea to a working page.

## What it does

1. You paste three or more known `Name, email` pairs for one company.
2. It compares each address against 12 common local-part patterns (`{first}.{last}`, `{f}{last}`,
   `{first}{last}`, `{last}.{first}`, ...), picks the dominant one, and scores confidence as
   "contacts that fit / contacts that had a usable name".
3. You paste a list of new names and it generates addresses in that pattern, with CSV export.

It reports exceptions instead of hiding them, and it says what it does not do: it does not verify
deliverability and it does not guess for people it has no evidence about.

## Why this is a growth play, not a demo

The highest-intent search in the contact-data category is `"<company> email format"` / `"<company>
email address format"` - someone already trying to reach a specific colleague. Every company domain
wants its own page answering that one question, and those pages compound: they index, they rank for a
name nobody is bidding on, and the tool on the page is what converts the visit.

`gen.py` is that page layer. Point it at a CSV of contacts and it writes one static page per company
domain, each carrying the derived pattern, the evidence count, and the same client-side generator:

```
python3 gen.py --csv sample.csv --out .
```

`acme-demo-com.html` is the output for the sample dataset, so the shape is inspectable without
running anything.

What to instrument once it is live: pages indexed, tool runs per page, generated rows copied or
downloaded, and signups per 1,000 tool runs. The copy/download action is the real conversion event -
a visit that generates addresses is a person with a list.

## Honest limits

- Patterns are inferred only from the contacts supplied. A company that uses two patterns (common
  after an acquisition) gets the dominant one plus an exception count.
- No MX, SMTP or catch-all checks. Those need a network call, and this page makes none.
- The sample dataset in `sample.csv` is synthetic (`acme-demo.com`). No real company's data is
  shipped in this repo.

## Run it locally

Any static server works:

```
python3 -m http.server 8080
```

Then open http://localhost:8080.

## Prompts used

Kept short on purpose: the value was in the constraints, not the prose. Every prompt below is one I
actually ran, in this order.

**1. Frame the build**

> I am answering a growth-hacking assessment for a B2B contact-data tool. I picked one of my five
> ideas to actually execute: a free tool plus a programmatic page layer that answers "what is
> <company>'s email format" for any domain. Build the smallest version that is genuinely useful to a
> sales rep with three known contacts for a company. One static page, no backend, no signup, no API
> key, no build step. It must work when opened from GitHub Pages.

**2. Specify the engine, not the UI**

> The input is lines of `Name, email`. Parse a first and last name, compare the local part against a
> fixed set of 12 local-part templates (first.last, flast, firstlast, f.last, first_last, first-last,
> first, last.first, lastfirst, lastf, firstl, last_first). Pick the template that the most contacts
> fit. Confidence = contacts that fit / contacts that had a usable name, not / total rows. Show which
> contacts did not fit instead of dropping them.

**3. Kill the fake precision**

> Do not print a percentage without showing the fraction behind it, and do not call anything
> "verified". The tool guesses syntax; it cannot know an inbox exists. Put that sentence on the page,
> not just in the README.

**4. Generation, with an escape hatch**

> Second input is a list of new names. Generate addresses in the detected pattern against the domain,
> with copy and CSV download. If no pattern was detected, generate nothing and say why.

**5. The growth layer**

> Write a small Python script that takes a CSV of contacts, groups by domain, runs the same pattern
> detection, and emits one static HTML page per company with the pattern, the evidence count and the
> working generator inline. This is the programmatic SEO layer; the tool is the conversion on the page.

**6. Review pass**

> Read the page as a stranger who has never heard of the product. Every claim on it must be true of
> the code as written. Remove anything that sounds like a pitch deck. Then check: does the sample data
> load, does detect run, does generate produce the right addresses for the sample names, and does the
> page work with no network at all?

**7. What I changed by hand after the model's first pass**

> The first version scored confidence over total rows, which punishes a line where the name was
> missing. Changed the denominator to rows with a usable name. The first version also silently dropped
> contacts that did not fit the winning template; that is the single most useful signal in the data, so
> it became a visible exception column.
