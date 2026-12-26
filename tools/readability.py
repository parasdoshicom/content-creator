#!/usr/bin/env python3
"""Free, local readability check. No paid tools.
Usage: readability.py FILE [FILE...]  -> grade level, long sentences, jargon flags, closer flags.
Flesch-Kincaid grade uses a heuristic syllable counter, so treat it as +/-1 grade.
A generic follow line on a regular post is a flag, not a requirement."""
import re, sys

JARGON = ["semantic layer","semantic model","ontology","orchestration","MCP","evals","eval","agentic",
 "write-back","writeback","LLM","RAG","context layer","control plane","verifier","blast radius",
 "SLA","ETL","ELT","dbt","KPI","WBR","stakeholder","leverage","paradigm","synergy","DS","DE","IC"]
FOLLOW_CTA = re.compile(r"\b(follow me|repost if this would help)\b", re.I)

def syllables(w):
    w = w.lower().strip(".,!?;:'\"()")
    if not w: return 0
    if len(w) <= 3: return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))

def analyze(text):
    body = re.sub(r"https?://\S+", "", text)
    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n+", body) if re.search(r"[A-Za-z]", s)]
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*", body)
    if not words or not sents: return None
    syl = sum(syllables(w) for w in words)
    grade = 0.39*len(words)/len(sents) + 11.8*syl/len(words) - 15.59
    long_s = [s.strip() for s in sents if len(re.findall(r"[A-Za-z']+", s)) > 20]
    jar = sorted({j for j in JARGON if re.search(r"(?<![A-Za-z])"+re.escape(j)+r"(?![A-Za-z])", body)})
    last = text.strip().splitlines()[-1] if text.strip() else ""
    return dict(words=len(words), sentences=len(sents), grade=round(grade,1),
                long_sentences=long_s, jargon=jar, generic_follow_cta=bool(FOLLOW_CTA.search(text)),
                ends_with_question=last.rstrip().endswith("?"))

if __name__ == "__main__":
    for f in sys.argv[1:]:
        r = analyze(open(f).read())
        if not r: print(f, "-> empty"); continue
        flag = "OK" if r["grade"] <= 8 else "SIMPLIFY"
        print(f"{f}\n  words={r['words']} sentences={r['sentences']} FK_grade={r['grade']} [{flag}] "
              f"generic_follow_CTA={r['generic_follow_cta']} ends_with_question={r['ends_with_question']}")
        if r["jargon"]: print("  jargon to explain or cut:", ", ".join(r["jargon"]))
        for s in r["long_sentences"]: print("  long sentence (>20 words):", s[:140])
