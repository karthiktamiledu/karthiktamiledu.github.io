import gzip, json, os, re, time
from collections import defaultdict

SOURCE = "raw-wiktextract-data.jsonl.gz"
CHAIN = {"inh", "inh+", "der", "der+", "bor", "bor+", "lbor"}
buckets = defaultdict(dict)
start = time.time()
lines = english = saved = 0

print(f"Reading {SOURCE}...", flush=True)

SPLIT = {"af", "affix", "com", "com+", "compound", "suf", "suffix",
         "pre", "prefix", "con", "confix", "blend"}

def split_parts(name, a, parent_lang):
    last = max((int(k) for k in a if k.isdigit()), default=1)
    parts = []
    for pos in range(2, last + 1):
        n = pos - 1
        raw = a.get(str(pos), "")
        term = re.sub(r"<.*>", "", raw).strip()
        if not term or term == "-":
            continue
        inline = re.search(r"<(?:t|gloss):([^>]*)>", raw)
        meaning = a.get(f"t{n}") or a.get(f"gloss{n}") or (inline and inline[1])
        code = a.get(f"lang{n}")
        if not code and ":" in term:
            code, term = term.split(":", 1)
        add_before = (name in ("suf", "suffix") and pos > 2) or (name in ("con", "confix") and pos == last)
        add_after = (name in ("pre", "prefix") and pos < last) or (name in ("con", "confix") and pos == 2)
        if add_before and not term.startswith("-"):
            term = "-" + term
        if add_after and not term.endswith("-"):
            term += "-"
        parts.append([code or parent_lang, term, meaning])
    return parts

with gzip.open(SOURCE, "rt", encoding="utf-8") as f:
    for line in f:
        lines += 1
        if lines % 100_000 == 0:
            print(f"{lines:,} lines | {english:,} English | {saved:,} saved | "
                  f"{time.time() - start:.0f}s", flush=True)

        e = json.loads(line)
        if e.get("lang_code") != "en":
            continue
        english += 1
        if str(e.get("etymology_number", 1)) != "1":
            continue

        chain = []
        code = "en"
        for t in e.get("etymology_templates", []):
            name, a = t["name"], t["args"]
            if name in SPLIT and a.get("1") == code:
                parts = split_parts(name, a, chain[-1][0] if chain else "English")
                if len(parts) > 1:
                    chain.append({"split": parts})
                    break
                continue
            term = a.get("3")
            if name not in CHAIN or not term or term == "-":
                continue
            exp = t.get("expansion", "")
            at = exp.find(a.get("4") or term)
            lang = (re.sub(r"^(Inherited|Borrowed|Derived) from ", "", exp[:at], flags=re.I).strip()
                    if at > 0 else a.get("2"))
            chain.append([lang, term, a.get("t") or a.get("gloss") or a.get("5")])
            code = a.get("2")

        if chain:
            key = re.sub(r"[^a-z0-9]", "-", e["word"].lower()[:2])
            if e["word"] not in buckets[key]:
                buckets[key][e["word"]] = chain
                saved += 1

print(f"Done reading. Writing {len(buckets):,} files...", flush=True)
os.makedirs("public/ety", exist_ok=True)
total = largest = 0
largest_name = ""

for i, (key, words) in enumerate(sorted(buckets.items()), 1):
    path = f"public/ety/{key}.json"
    with open(path, "w", encoding="utf-8") as out:
        json.dump(words, out, ensure_ascii=False, separators=(",", ":"))
    size = os.path.getsize(path)
    total += size
    if size > largest:
        largest, largest_name = size, path
    if i % 100 == 0:
        print(f"Wrote {i:,}/{len(buckets):,} files", flush=True)

print(f"Finished in {time.time() - start:.0f}s")
print(f"Words saved: {saved:,}")
print(f"Total size: {total / 1e6:.1f} MB")
print(f"Largest file: {largest_name} ({largest / 1e6:.1f} MB)")