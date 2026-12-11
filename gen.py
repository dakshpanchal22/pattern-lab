#!/usr/bin/env python3
"""Generate one static "email format" page per company domain from a contacts CSV.

This is the programmatic layer of Pattern Lab: the tool is what converts a visit,
these pages are what gets the visit in the first place.

Usage:
    python3 gen.py --csv sample.csv --out .
"""
import argparse
import csv
import html
import os
import re
from collections import defaultdict

TEMPLATES = [
    ("{first}.{last}", lambda f, l: f"{f}.{l}"),
    ("{f}{last}", lambda f, l: f"{f[0]}{l}"),
    ("{first}{last}", lambda f, l: f"{f}{l}"),
    ("{f}.{last}", lambda f, l: f"{f[0]}.{l}"),
    ("{first}_{last}", lambda f, l: f"{f}_{l}"),
    ("{first}-{last}", lambda f, l: f"{f}-{l}"),
    ("{first}", lambda f, l: f),
    ("{last}.{first}", lambda f, l: f"{l}.{f}"),
    ("{last}{first}", lambda f, l: f"{l}{f}"),
    ("{last}{f}", lambda f, l: f"{l}{f[0]}"),
    ("{first}{l}", lambda f, l: f"{f}{l[0]}"),
    ("{last}_{first}", lambda f, l: f"{l}_{f}"),
]


def norm(s):
    return re.sub(r"[^a-z]", "", (s or "").lower())


def split_name(name):
    toks = [t for t in re.split(r"[\s.,]+", (name or "").strip()) if t]
    if len(toks) < 2:
        return None, None
    return norm(toks[0]), norm(toks[-1])


def detect(rows):
    """rows: list of (name, email). Returns (template_label, matched, usable, exceptions)."""
    counts = defaultdict(int)
    exceptions = []
    usable = 0
    for name, email in rows:
        local = email.split("@")[0]
        f, l = split_name(name)
        if not f or not l:
            continue
        usable += 1
        hit = None
        for label, fn in TEMPLATES:
            if fn(f, l) == local.lower():
                hit = label
                break
        if hit:
            counts[hit] += 1
        else:
            exceptions.append((name, local))
    if not counts:
        return None, 0, usable, exceptions
    best = max(counts.items(), key=lambda kv: kv[1])
    return best[0], best[1], usable, exceptions


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{domain} email format: {label} (pattern lab)</title>
<meta name="description" content="What email format does {domain} use? Derived pattern {label}, from {usable} known contacts. Generate a colleague's address in one paste." />
<style>
body{{margin:0;background:#0d1117;color:#e6edf3;font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif}}
.wrap{{max-width:760px;margin:0 auto;padding:32px 20px 60px}}
a{{color:#58a6ff;text-decoration:none}} a:hover{{text-decoration:underline}}
h1{{font-size:28px;line-height:1.25;letter-spacing:-.3px;margin:0 0 10px}}
.lede{{color:#8b98a8;margin:0 0 26px}}
.card{{background:#151b23;border:1px solid #232b36;border-radius:12px;padding:18px;margin:0 0 18px}}
.pattern{{font:600 26px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;color:#3fb950}}
.meta{{color:#8b98a8;font-size:13px;margin-top:6px}}
table{{width:100%;border-collapse:collapse;font-size:13px;margin-top:12px}}
th,td{{text-align:left;padding:7px 8px;border-bottom:1px solid #232b36}}
th{{color:#8b98a8;font-weight:500;font-size:12px;text-transform:uppercase;letter-spacing:.4px}}
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}}
label{{display:block;font-size:13px;color:#8b98a8;margin:12px 0 6px}}
textarea,input{{width:100%;background:#0b0f14;border:1px solid #232b36;color:#e6edf3;border-radius:8px;padding:10px 12px;font:13px/1.5 ui-monospace,Menlo,monospace}}
textarea{{min-height:110px;resize:vertical}}
button{{background:#3fb950;color:#06130a;border:0;border-radius:8px;padding:9px 15px;font-weight:600;margin-top:10px;cursor:pointer}}
.note{{color:#8b98a8;font-size:12.5px;margin-top:8px}}
</style>
</head>
<body>
<div class="wrap">
  <h1>{domain} email format</h1>
  <p class="lede">Derived from {usable} known contacts at this domain, {matched} of which fit the same rule.</p>

  <div class="card">
    <div class="pattern">{label}</div>
    <div class="meta">{matched} of {usable} contacts fit &middot; {exceptions} exception(s)</div>
  </div>

  <div class="card">
    <strong>Generate an address</strong>
    <label for="names">Names, one per line</label>
    <textarea id="names" spellcheck="false" placeholder="Arjun Patel"></textarea>
    <button id="go">Generate</button>
    <label for="out">Output</label>
    <textarea id="out" readonly spellcheck="false"></textarea>
    <p class="note">Syntax-level guesses. This does not check whether an inbox exists.</p>
  </div>

  <p class="note">
    Built by <a href="https://github.com/dakshpanchal22/pattern-lab">Pattern Lab</a>, a free tool that finds a
    company's email pattern from a few known contacts. Runs in your browser; nothing is uploaded.
  </p>
</div>
<script>
var T = {js_fn};
document.getElementById("go").addEventListener("click", function(){{
  var domain = {domain_js};
  var lines = document.getElementById("names").value.split("\\n").map(function(s){{return s.trim();}}).filter(Boolean);
  var out = [];
  lines.forEach(function(line){{
    var toks = line.replace(/[.,]/g," ").split(/\\s+/).filter(Boolean);
    if(toks.length < 2) return;
    var f = toks[0].toLowerCase().replace(/[^a-z]/g,"");
    var l = toks[toks.length-1].toLowerCase().replace(/[^a-z]/g,"");
    if(!f || !l) return;
    out.push(T(f,l) + "@" + domain);
  }});
  document.getElementById("out").value = out.join("\\n");
}});
</script>
</body>
</html>
"""

JS_FNS = {
    "{first}.{last}": "function(f,l){return f+'.'+l;}",
    "{f}{last}": "function(f,l){return f[0]+l;}",
    "{first}{last}": "function(f,l){return f+l;}",
    "{f}.{last}": "function(f,l){return f[0]+'.'+l;}",
    "{first}_{last}": "function(f,l){return f+'_'+l;}",
    "{first}-{last}": "function(f,l){return f+'-'+l;}",
    "{first}": "function(f,l){return f;}",
    "{last}.{first}": "function(f,l){return l+'.'+f;}",
    "{last}{first}": "function(f,l){return l+f;}",
    "{last}{f}": "function(f,l){return l+f[0];}",
    "{first}{l}": "function(f,l){return f+l[0];}",
    "{last}_{first}": "function(f,l){return l+'_'+f;}",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", default=".")
    args = ap.parse_args()

    by_domain = defaultdict(list)
    with open(args.csv, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            email = (row.get("email") or "").strip()
            if "@" not in email:
                continue
            by_domain[email.split("@")[1].lower()].append((row.get("name", ""), email))

    os.makedirs(args.out, exist_ok=True)
    for domain, rows in sorted(by_domain.items()):
        label, matched, usable, exceptions = detect(rows)
        if not label:
            print(f"skip {domain}: no consistent pattern")
            continue
        page = PAGE.format(
            domain=html.escape(domain),
            domain_js=html.escape('"' + domain + '"'),
            label=label,
            matched=matched,
            usable=usable,
            exceptions=len(exceptions),
            js_fn=JS_FNS[label],
        )
        path = os.path.join(args.out, domain.replace(".", "-") + ".html")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(page)
        print(f"{path}  {label}  {matched}/{usable}")


if __name__ == "__main__":
    main()
