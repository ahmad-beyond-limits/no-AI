"""Offline review coverage for exact texts. Only JSON stdin/stdout, no stored data.

plan  {"texts":["..."],"mode":"edit","split":{}} -> revision, units
check same input plus revision and rows -> coverage or a nonzero exit
Each row is [id, exact excerpt, disposition, paragraph role, document role].
This checks the coverage record, never the quality or truth of a judgment.
"""
import hashlib
import json
import re
import sys


class Invalid(ValueError):
    pass


# Prefer extra review units to lost text. Read false splits in context.
ENDS = re.compile(r"""(?:[.!?…؟۔।॥]+(?=["'”’»›)\]}*_~]*(?:\s|$))|[。！？]+)["'”’»›)\]}*_~]*""")
SHORT = re.compile(r"(?:^|\s)(?:mr|mrs|ms|dr|prof|sr|gen|rev|e\.g|i\.e)\.$", re.I)
MARKER = re.compile(r"^\s*(?:[-*+•]|\d+[.)])\s+")
PLACEHOLDERS = {"", "-", "...", "…", "ok", "pass", "yes", "good", "fine",
                "n/a", "na", "none", "tbd", "todo", "done", "checked",
                "reviewed", "pending", "skip", "same", "ditto", "as above"}
ACTIONS = {"keep", "recast", "merge", "split", "omit", "protected", "ready"}


def chunks(paragraph):
    start = 0
    lead = MARKER.match(paragraph)
    for match in ENDS.finditer(paragraph):
        end = match.end()
        if lead and end <= lead.end():
            continue
        piece = paragraph[start:end].strip()
        if not piece:
            continue
        if match.group() == "." and SHORT.search(piece) and paragraph[end:].strip():
            continue
        yield piece
        start = end
    if paragraph[start:].strip():
        yield paragraph[start:].strip()


def real(value):
    return isinstance(value, str) and bool(value.strip())


def plan(data):
    if not isinstance(data, dict):
        raise Invalid("Supply a JSON object.")
    mode = data.get("mode","edit")
    if mode not in ("edit","audit"):
        raise Invalid("Use edit or audit mode.")
    texts = data.get("texts")
    split = data.get("split", {})
    if not isinstance(texts, list) or not texts or not all(real(t) for t in texts):
        raise Invalid("Supply an ordered list of nonempty texts.")
    if not isinstance(split, dict):
        raise Invalid("split must map unit IDs to lists of exact text fragments.")
    units = {}
    used = set()
    for t, text in enumerate(texts, 1):
        paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
        for p, para in enumerate(paragraphs, 1):
            for s, sentence in enumerate(chunks(para), 1):
                key = f"T{t}.P{p}.S{s}"
                if key not in split:
                    units[key] = sentence
                    continue
                parts = split[key]
                if not isinstance(parts, list) or len(parts) < 2 or not all(real(v) for v in parts):
                    raise Invalid("Invalid split for " + key)
                if "".join(parts) != sentence:
                    raise Invalid("Split must retain all characters including spaces in " + key)
                for k, part in enumerate(parts, 1):
                    units[f"{key}.{k}"] = part.strip()
                used.add(key)
    if not units or set(split) != used:
        raise Invalid("No units or unknown split IDs. Run plan on the current text.")
    payload = json.dumps([mode, texts, list(units.items())], ensure_ascii=False, separators=(",", ":"))
    version = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]
    return {"revision": version, "units": units}


def check(data):
    manifest = plan(data)
    if data.get("revision") != manifest["revision"]:
        raise Invalid("Missing or stale revision. Review the current texts in context.")
    rows = data.get("rows")
    if not isinstance(rows, list):
        raise Invalid("Supply one review row per unit.")
    units = manifest["units"]
    seen = set()
    for pos, row in enumerate(rows, 1):
        if not isinstance(row, list) or len(row) != 5 or not all(real(v) for v in row):
            raise Invalid(f"Row {pos} needs five nonempty strings.")
        key, span, action, local, whole = row
        if key not in units or key in seen:
            raise Invalid(f"Unknown or duplicate ID in row {pos}.")
        if span not in units[key] or (any(c.isalnum() for c in units[key]) and not any(c.isalnum() for c in span)):
            raise Invalid("Missing exact wording for " + key)
        if action not in ACTIONS:
            raise Invalid("Unresolved or unknown disposition for " + key)
        final = key.startswith(f"T{len(data['texts'])}.")
        if data.get("mode", "edit") == "edit" and final and action not in ("ready", "protected"):
            raise Invalid("Final wording requires a fresh check for " + key)
        if any(v.strip().casefold().rstrip(".! ") in PLACEHOLDERS for v in (local, whole)):
            raise Invalid("Supply both contextual roles for " + key)
        seen.add(key)
    missing = [k for k in units if k not in seen]
    if missing:
        raise Invalid(f"{len(missing)} units missing. First IDs: " + ", ".join(missing[:12]))
    return {"coverage": "complete", "revision": manifest["revision"], "units": len(units)}


def main():
    try:
        if len(sys.argv) != 2 or sys.argv[1] not in ("plan", "check"):
            raise Invalid("Usage: review_coverage.py plan|check < JSON")
        data = json.load(sys.stdin)
        result = (plan if sys.argv[1] == "plan" else check)(data)
        print(json.dumps(result, ensure_ascii=False))
    except (Invalid, json.JSONDecodeError, UnicodeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
