"""Optional local check for text reuse and number changes. Takes JSON on stdin.
Input {"sources": ["text 1", "text 2"], "revision": "text"}.
Paragraphs use blank lines. All reported indexes start at 1. No text is saved.
"""
from collections import Counter
from difflib import SequenceMatcher
import json
import re
import sys
import unicodedata


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n[ \t]*\n+", text.replace("\r\n", "\n").replace("\r", "\n")) if p.strip()]


def words(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    return re.findall(r"[^\W_]+(?:'[^\W_]+)*", text)


def numbers(text):
    return set(re.findall(r"(?<!\w)[+−-]?\d+(?:[.,:/–-]\d+)*%?", unicodedata.normalize("NFKC", text)))


def compare(sources, revision):
    if not (isinstance(sources, list) and sources and all(isinstance(s, str) and s.strip() for s in sources)
            and isinstance(revision, str) and revision.strip()):
        raise ValueError("Supply nonempty plain text for each source and the revision.")
    target = [words(p) for p in paragraphs(revision)]
    flat, locations, index = [], [], {}
    for j, tokens in enumerate(target, 1):
        for token in tokens:
            index.setdefault(token, []).append(len(flat))
            flat.append(token)
            locations.append(j)
    counts = [Counter(t) for t in target]
    hits = []
    values = set()
    for i, source in enumerate(sources, 1):
        values.update(numbers(source))
        for k, para in enumerate(paragraphs(source), 1):
            tokens = words(para)
            if not tokens:
                continue
            found = False
            n = len(tokens)
            for start in index.get(tokens[0], ()):
                if flat[start:start+n] == tokens:
                    end = start + n - 1
                    span = [locations[start], locations[end]]
                    mode = "whole" if span[0] == span[1] and len(target[span[0]-1]) == n else "embedded_or_split"
                    hits.append([i, k, span[0], span[1], mode])
                    found = True
            if found or n < 8:
                continue
            source_counts = Counter(tokens)
            for j, other in enumerate(target, 1):
                if min(n, len(other)) < 0.68 * max(n, len(other)):
                    continue
                overlap = sum((source_counts & counts[j-1]).values()) / max(n, len(other))
                if overlap < 0.68:
                    continue
                if overlap >= 0.9 or SequenceMatcher(None, tokens, other, autojunk=False).ratio() >= 0.80:
                    hits.append([i, k, j, j, "similar"])
    after = numbers(revision)
    return {"columns": ["source", "source_paragraph", "revision_start", "revision_end", "reason"],
            "review": hits, "numbers_only_in_revision": sorted(after-values),
            "numbers_only_in_sources": sorted(values-after)}


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin)
        print(json.dumps(compare(data["sources"], data["revision"]), ensure_ascii=False))
    except (TypeError, ValueError, KeyError):
        sys.exit('Expected {"sources":["draft one","draft two"],"revision":"revised text"} with nonempty text.')
