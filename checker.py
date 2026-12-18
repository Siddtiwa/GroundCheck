"""Small, deterministic rules for checking explicitly stated facts."""

import re

_WORDS = re.compile(r"(?<!\w)[+-]?\d+(?:\.\d+)?%?|[^\W_]+", re.UNICODE)
_STOP = {"the", "a", "an", "and", "in", "of", "is", "are", "to", "was", "were"}
_VERB = re.compile(
    r"^(.+?)\s+(opened|closed|expanded|has|have|employs|employ|is|are|was|were)\s+(.+)$",
    re.IGNORECASE,
)


def sentences(text: str) -> list[str]:
    """Split simple sentences while retaining their original wording."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text.strip())
            if part.strip()]


def claims(text: str) -> list[str]:
    """Separate simple coordinated clauses, retaining shared subjects."""
    result = []
    for sentence in sentences(text):
        parts = re.split(r"\s+and\s+", sentence.rstrip(".!?"), flags=re.IGNORECASE)
        first = fact(parts[0])
        if len(parts) == 2 and first:
            second = parts[1]
            if fact(second):
                result.extend([parts[0] + ".", second + "."])
                continue
            if re.match(r"^(opened|closed|expanded|employs|has|is)\s+", second, re.I):
                subject = _VERB.fullmatch(parts[0].strip()).group(1)
                result.extend([parts[0] + ".", subject + " " + second + "."])
                continue
        result.append(sentence)
    return result


def words(text: str) -> tuple[str, ...]:
    return tuple(_WORDS.findall(text.casefold()))


def content(text: str) -> set[str]:
    return set(words(text)) - _STOP


def coverage(claim: str, evidence: list[str]) -> float:
    """Fraction of distinct claim content words found in the reference evidence."""
    terms = content(claim)
    found = set().union(*(content(sentence) for sentence in evidence))
    return len(terms & found) / len(terms) if terms else 0.0


def closest_evidence(claim: str, source: list[str]) -> list[str]:
    """Choose one sentence using shared content words outside the document topic."""
    if not source:
        return []
    counts = {}
    for sentence in source:
        for word in content(sentence):
            counts[word] = counts.get(word, 0) + 1
    topic = {word for word, count in counts.items() if count > len(source) / 2}
    terms = content(claim) - topic
    best = max(source, key=lambda sentence: len(terms & content(sentence)))
    return [best] if terms & content(best) else []


def missing_explanation(claim: str, source: list[str]) -> str:
    """Describe absent words separately from insufficient factual evidence."""
    found = set().union(*(content(sentence) for sentence in source))
    missing = list(dict.fromkeys(word for word in words(claim)
                                 if word in content(claim) and word not in found))
    if missing:
        return "Evidence is insufficient. No reference sentence mentions: " + ", ".join(missing) + "."
    return "Relevant words appear, but the evidence is insufficient to establish the claim."


def fact(sentence: str):
    """Parse a limited subject/verb/complement pattern, retaining context."""
    match = _VERB.fullmatch(sentence.strip().rstrip(".!?"))
    if not match:
        return None
    subject, verb, complement = match.groups()
    return words(subject), verb.casefold(), words(complement)


def relation(claim: str, sentence: str) -> str | None:
    """Return a verdict only for an aligned, explicitly comparable fact."""
    if words(claim) == words(sentence) and words(claim):
        return "SUPPORTED"
    left, right = fact(claim), fact(sentence)
    if not left or not right or left[:2] != right[:2]:
        return None
    _, verb, a = left
    _, _, b = right
    # Compare polarity only for the same copula and identical complement.
    if verb in {"is", "are", "was", "were"}:
        if (a[:1] == ("not",) and a[1:] == b or
                b[:1] == ("not",) and b[1:] == a):
            return "CONTRADICTED"
    # Compare one numeric value only when all surrounding words match.
    # For counts, trailing qualifiers (including dates and units) must match.
    numeric_position = None
    if verb in {"opened", "closed", "expanded"} and len(a) >= 2 and a[0] == "in":
        numeric_position = 1
    elif verb in {"has", "have", "employs", "employ"}:
        numeric_position = 0
    if numeric_position is not None:
        i = numeric_position
        if (len(a) == len(b) and len(a) > i and a[i].isdigit() and b[i].isdigit()
                and not {"or", "about", "approximately", "least", "more", "than"} & set(a)
                and a[i] != b[i] and a[:i] == b[:i] and a[i + 1:] == b[i + 1:]):
            return "CONTRADICTED"
    return None


def components(claim: str) -> list[str]:
    """Expand simple conjunctions for verification while keeping the claim intact."""
    parts = re.split(r"\s+and\s+", claim.rstrip(".!?"), flags=re.IGNORECASE)
    if len(parts) < 2:
        return [claim]
    first = fact(parts[0])
    if not first:
        return [claim]
    subject, verb, _ = first
    result = [parts[0] + "."]
    for part in parts[1:]:
        if fact(part):
            result.append(part + ".")
        elif verb in {"has", "have"} and re.match(r"^(a|an|the|\d+)\s+", part, re.I):
            result.append(" ".join((*subject, verb, part)) + ".")
        else:
            return [claim]
    return result


def component_label(part: str, claim: str) -> str:
    """Use the original noun phrase for a shared-subject component."""
    first = _VERB.fullmatch(claim.rstrip(".!?"))
    if first:
        prefix = first.group(1) + " " + first.group(2) + " "
        if part.casefold().startswith(prefix.casefold()):
            return part[len(prefix):].rstrip(".!?")
    return part.rstrip(".!?")


def check(reference: str, answer: str) -> list[dict]:
    """Check each answer sentence against original reference sentences."""
    source = sentences(reference)
    results = []
    for claim in claims(answer):
        exact = [s for s in source if words(claim) == words(s) and words(claim)]
        if exact:
            results.append({"claim": claim, "verdict": "SUPPORTED", "evidence": exact,
                            "explanation": "The reference states the same words explicitly.",
                            "coverage": coverage(claim, exact)})
            continue
        parts = components(claim)
        matched = []
        conflicts = []
        unverified = []
        for part in parts:
            comparisons = [(s, relation(part, s)) for s in source]
            supported = [s for s, verdict in comparisons if verdict == "SUPPORTED"]
            contradicted = [s for s, verdict in comparisons if verdict == "CONTRADICTED"]
            matched.append(supported)
            conflicts.extend(contradicted)
            if not supported and not contradicted:
                unverified.append(component_label(part, claim))
        if conflicts:
            verdict = "CONTRADICTED"
            evidence = [s for s in source if s in conflicts or any(s in m for m in matched)]
            explanation = "An aligned subject, property and context contain conflicting values or polarity."
        elif all(matched):
            verdict = "SUPPORTED"
            evidence = [s for s in source if any(s in m for m in matched)]
            explanation = "The reference explicitly states each recognized factual component."
        elif any(matched):
            verdict = "PARTIAL"
            evidence = [s for s in source if any(s in m for m in matched)]
            explanation = ("The reference explicitly supports a factual component. Unverified: "
                           + ", ".join(unverified) + ".")
        else:
            verdict = "UNSUPPORTED"
            evidence = closest_evidence(claim, source)
            shared = any(content(claim) & content(s) for s in source)
            explanation = (missing_explanation(claim, source) if shared
                           else "No relevant evidence was found in the reference.")
        result = {"claim": claim, "verdict": verdict, "evidence": evidence,
                  "explanation": explanation, "coverage": coverage(claim, evidence)}
        if verdict == "PARTIAL":
            result["unverified"] = unverified
        results.append(result)
    return results
