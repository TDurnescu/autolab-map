import re
from ..schema import ExtractResult

CAPABILITY_HINTS = [
  r"robotic (chemistry|synthesis|workcell|platform)",
  r"high[- ]throughput (experimentation|screening)",
  r"closed[- ]loop (optimization|experiments?)",
  r"materials acceleration platform",
  r"autonomous (lab|laboratory|science)",
  r"self[- ]driving (lab|laboratory)",
  r"bayesian optimization",
]

def extract_simple(text: str, url: str) -> ExtractResult:
    caps = []
    for pat in CAPABILITY_HINTS:
        if re.search(pat, text, flags=re.I):
            caps.append(re.sub(r"\\", "", pat))
    # crude earliest year
    years = [int(y) for y in re.findall(r"\b(20[01]\d|202\d|203\d)\b", text)]
    yr = min(years) if years else None
    # goals heuristic
    goals = None
    m = re.search(r"(Our (goal|mission|vision).{0,240})", text, re.I)
    if m: goals = m.group(1)

    snippets = []
    for c in caps:
        snippets.append({"field":"capabilities","quote":c,"url":url,"confidence":0.4})
    if goals:
        snippets.append({"field":"stated_goals","quote":goals,"url":url,"confidence":0.3})

    return ExtractResult(
        capabilities=sorted(set(caps)),
        stated_goals=goals,
        compounds=[],  # add later with a chem NER pass
        earliest_evidence_year=yr,
        snippets=snippets
    )