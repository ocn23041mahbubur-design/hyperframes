#!/usr/bin/env python3
"""Download the open-access PDFs listed in papers.tsv into pdf/. Safe to re-run."""
import csv, re, subprocess, pathlib
from concurrent.futures import ThreadPoolExecutor
here = pathlib.Path(__file__).resolve().parent
out = here / "pdf"; out.mkdir(exist_ok=True)
with open(here / "papers.tsv", encoding="utf-8") as fh:
    rows = list(csv.reader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))

def get(job):
    i, (_, author, year, title, doi, url) = job
    slug = re.sub(r"[^A-Za-z0-9]+", "_", f"{author} {year} {title[:60]}").strip("_")
    f = out / f"{i:02d}_{slug}.pdf"
    if f.exists(): return None
    tmp = f.with_suffix(".part")
    r = subprocess.run(["curl", "-sL", "-m", "50", "-o", str(tmp), "-w", "%{http_code}", url], capture_output=True, text=True)
    if r.returncode == 0 and tmp.exists() and tmp.read_bytes()[:5] == b"%PDF-":
        tmp.rename(f); return None
    tmp.unlink(missing_ok=True)
    return f"FAILED {i} {r.stdout} {url}"

with ThreadPoolExecutor(4) as ex: bad = [b for b in ex.map(get, enumerate(rows, 1)) if b]
print(f"{len(rows)-len(bad)}/{len(rows)} PDFs in {out}")
print("\n".join(bad))
