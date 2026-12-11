"""Conservative user-only memory extraction and lexical retrieval."""
import json
import re
from datetime import date

def validate(raw, messages):
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return []
    if not isinstance(data, list):
        return []
    sources = [m['content'] for m in messages if m['role'] == 'user']
    facts = []
    for item in data:
        if not isinstance(item, dict):
            continue
        fact, evidence = item.get('fact'), item.get('evidence')
        if not isinstance(fact, str) or not isinstance(evidence, str):
            continue
        if not evidence.strip() or not any(evidence in s for s in sources):
            continue
        if not 3 <= len(fact.strip()) <= 240 or fact.strip().lower() == 'none':
            continue
        facts.append(fact.strip())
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
