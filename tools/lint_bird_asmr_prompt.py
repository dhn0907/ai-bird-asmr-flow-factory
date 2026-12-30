import argparse, pathlib, re, sys

COMMON_BANNED = [
    (r"\bcm\b|\bcentimeters?\b", "Do not use 'cm/centimeters' — use everyday object scale comparisons"),
    (r"\bmm\b|\bmillimeters?\b", "Do not use 'mm/millimeters' — use everyday object scale comparisons"),
    (r"\binch\b|\binches\b", "Do not use 'inch/inches'"),
    (r"\bcircle\b", "Avoid 'circle'"),
    (r"\bsilhouette\b", "Avoid 'silhouette'"),
    (r"\boverhead\b", "Avoid 'overhead'"),
    (r"\bring\b", "Avoid 'ring'"),
    (r"\bmelt(s|ing)?\b", "Avoid 'melt/melting'"),
    (r"\btripod\b", "BANNED: 'tripod' makes AI draw a camera stand! Use 'fixed eye-level camera'"),
    (r"\bhard\s+cut\b", "BANNED (Rule 8): 'hard cut' on a static wildlife background causes birds to morph! Use 'ONE continuous unbroken single-take'"),
    (r"\b(morph|morphs|morphing|transform|transforms|transforming|teleport|teleports|vanish|vanishes|disappear|disappears)\b",
     "BANNED (Physics Guard): Avoid morph/transform/vanish/teleport words — describe natural physical flight/movement instead"),
    (r"\b(choir|singing|vocals|voiceover|narration|pop|edm|rap|rock)\b",
     "BANNED: vocals/pop/voiceover ruin nature ASMR!"),
    (r"\b(no|not|never|zero|without|don't)\b", "Use 100% Positive Framing — remove negative words"),
    (r"black screen|white screen", "Avoid 'black screen / white screen'"),
]

PURE_ASMR_EXTRA = [
    (r"\b(music|piano|guitar|violin|melody|song|soundtrack)\b",
     "BANNED in pure-asmr mode: use --mode acoustic-chill if you want soft acoustic guitar bed"),
]

# Strong physical action verbs used to estimate per-segment Physics Budget (Rule 13)
ACTION_VERBS_RE = re.compile(
    r"\b(flies|fly|lands|hops|hop|jumps|jump|leaps|plucks|picks|dips|eats|swallows|drinks|sips|"
    r"chirps|flutters|launches|chases|scrambles|grabs|dashes|drums|taps|bathes|splashes|dives)\b",
    re.I,
)

TIME_SEGMENT_RE = re.compile(r"(?:^|\n)\s*\[?(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)s\]?([^\n]+)", re.I)


def check_physics_budget(txt: str) -> list[str]:
    errs = []
    # 1. Per-segment action density check (catches cramming eating + hopping + drinking + fleeing into <= 6s)
    for m in TIME_SEGMENT_RE.finditer(txt):
        t0, t1, body = float(m.group(1)), float(m.group(2)), m.group(3)
        # Strip optional parenthetical header like "(Visitor 2 — Cardinal Eats & Flies Away):" so header words aren't double-counted
        body = re.sub(r"^\s*\([^)]*\)\s*:?\s*", "", body)
        dur = t1 - t0
        if dur <= 0:
            errs.append(f"Invalid time segment {t0}-{t1}s")
            continue
        verbs = ACTION_VERBS_RE.findall(body)
        # Allow up to ~1.4 action verbs per second (e.g., 5.4s segment allows <= 7 verbs; 5.5s with eating+hopping+drinking+chirping+fleeing hits 9+)
        max_verbs = max(5, int(round(dur * 1.45)))
        if len(verbs) > max_verbs:
            errs.append(
                f"PHYSICS OVERLOAD (Rule 13) in {t0}-{t1}s ({dur:.1f}s): {len(verbs)} action verbs ({verbs}) > limit {max_verbs}. "
                f"Keep 1 species = 1 main action in place!"
            )
    # 2. Food noun collision check (Rule 14: calling two different piles 'peanut')
    has_whole_peanut = bool(re.search(r"\bwhole\s+(?:unshelled\s+)?peanuts?\b", txt, re.I))
    has_shelled_peanut = bool(re.search(r"\bshelled\s+peanuts?\b|\bpeanut\s+hal(?:f|ves)\b", txt, re.I))
    if has_whole_peanut and has_shelled_peanut:
        errs.append(
            "FOOD NOUN COLLISION (Rule 14): Prompt uses 'peanut' for BOTH whole and shelled sections! "
            "Separate nouns cleanly (e.g., 'large rough tan peanut pods' vs 'small smooth pale ivory-cream peeled nuts')."
        )
    return errs


def lint_file(path_str: str, mode: str) -> bool:
    p = pathlib.Path(path_str)
    if not p.exists():
        print(f"ERROR: File not found: {p}")
        return False
    txt = p.read_text(encoding="utf-8")
    words = len(txt.split())
    errors = []
    if words > 550:
        errors.append(f"Word count {words} > 550 limit for crisp Nature ASMR")
    patterns = COMMON_BANNED + (PURE_ASMR_EXTRA if mode == "pure-asmr" else [])
    for pat, msg in patterns:
        hits = re.findall(pat, txt, re.I)
        if hits:
            errors.append(f"Matched {hits}: {msg}")
    # Rule 11 check: breeze/wind combined with microphone causes harsh 0-4s hum
    if re.search(r"\b(breeze|wind)\b", txt, re.I) and re.search(r"\bmicrophone\b", txt, re.I):
        errors.append("BANNED (Rule 11): 'wind/breeze' + 'microphone' causes harsh 0-4s hum! Use 'crystal-clean still outdoor air'")
    errors.extend(check_physics_budget(txt))
    if "asmr" not in txt.lower():
        errors.append("Missing explicit 'ASMR' audio texture lock")
    if "9:16" not in txt:
        errors.append("Missing '9:16' vertical aspect lock")
    if not re.search(r"\b(11|12|13|14|15)-second\b", txt, re.I):
        errors.append("Missing explicit clip duration lock (e.g., '15-second' or '13-second')")
    if errors:
        print(f"FAIL | {p.name} | mode: {mode} | words: {words}")
        for e in errors:
            print(f"  - {e}")
        return False
    print(f"PASS | {p.name} | mode: {mode} | words: {words} | 0 errors")
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--mode", choices=["pure-asmr", "acoustic-chill"], default="pure-asmr")
    args = ap.parse_args()
    ok = all(lint_file(f, args.mode) for f in args.files)
    sys.exit(0 if ok else 1)
