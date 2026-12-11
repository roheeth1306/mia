"""Conservative user-only memory extraction and lexical retrieval."""
import json
import re
from datetime import date

def validate(raw, messages):
    """Keep only facts whose evidence really appears in a user message."""
    if isinstance(raw, (list, dict)):
        data = raw
    else:
        text = str(raw or "").strip()
        # Models sometimes wrap JSON in markdown fences.
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE)
        try:
            data = json.loads(text)
        except (ValueError, TypeError):
            return []
    if not isinstance(data, list):
        return []
    sources = [str(m.get("content", "")) for m in messages if m.get("role") == "user"]
    lower_sources = [s.lower() for s in sources]
    facts = []
    for item in data:
        if not isinstance(item, dict):
            continue
        fact, evidence = item.get("fact"), item.get("evidence")
        if not isinstance(fact, str) or not isinstance(evidence, str):
            continue
        needle = " ".join(evidence.split()).lower()
        if not needle or not any(needle in source for source in lower_sources):
            continue
        fact = " ".join(fact.split())
        if not 3 <= len(fact) <= 240 or fact.lower() == "none":
            continue
        facts.append(fact)
    return facts

def merge(old, new, limit=100):
    result = {}
    for fact in [*old, *new]:
        if isinstance(fact, str) and fact.strip() and fact.strip().lower() != 'none':
            result[' '.join(fact.lower().split())] = fact.strip()
    return list(result.values())[-limit:]

def retrieve(facts, query, limit=5):
    stop = set('i me my the a an is are was what do did you about to of in and it tell remember'.split())
    def tokens(s):
        return set(re.findall(r'\w+', s.lower())) - stop
    q = tokens(query)
    ranked = sorted(enumerate(facts), key=lambda p: (len(tokens(p[1]) & q), p[0]), reverse=True)
    return [f for _, f in ranked if tokens(f) & q][:limit]
