"""Sentence-level policy checks using only the Python standard library."""

import argparse
import re

from examples import CASES, REFERENCE

STOP = set("a an the is are was were be to of for on in can do does did and".split())
NEGATIVE = {"no", "not", "never", "without", "cannot"}
# Limit stemming to familiar policy terms to avoid stripping arbitrary endings.
FORMS = {
    root + suffix: root
    for root in ("return", "refund", "cover", "accept", "ship", "product",
                 "fee", "day", "customer", "purchase", "method")
    for suffix in ("s", "ed")
}


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def features(sentence):
    text = sentence.lower().replace("’", "'").replace("n't", " not")
    words = set(re.findall(r"[a-z]+", text))
    terms = {FORMS.get(w, w) for w in words - STOP - NEGATIVE}
    numbers = set(re.findall(r"\d+(?:\.\d+)?", text))
    return terms, numbers, bool(words & NEGATIVE)


def assess(claim, evidence):
    terms, numbers, negative = features(claim)
    other, values, negated = features(evidence)
    coverage = len(terms & other) / max(1, len(terms))

    if coverage < 0.5:
        return coverage, "unsupported", "Too few matching words."
    if negative != negated:
        return coverage, "unsupported", "Negation conflict."
    if not numbers <= values:
        expected = ", ".join(sorted(values)) or "none"
        actual = ", ".join(sorted(numbers))
        return coverage, "partial", f"Number mismatch (claim {actual}, evidence {expected})."
    if coverage < 0.8:
        return coverage, "partial", "Only some words match."
    return coverage, "supported", "Enough words match and no conflict was detected."


def check(reference, answer):
    """Use the closest sentence, preferring a consistent match on ties."""
    policy = sentences(reference) or [""]
    rank = {"unsupported": 0, "partial": 1, "supported": 2}
    results = []
    for claim in sentences(answer):
        matches = [(assess(claim, s), s) for s in policy]
        (coverage, verdict, reason), evidence = max(
            matches, key=lambda m: (m[0][0], rank[m[0][1]])
        )
        results.append(dict(claim=claim, verdict=verdict, word_coverage=coverage,
                            evidence=evidence, reason=reason))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference")
    parser.add_argument("--answer")
    parser.add_argument("--require", type=int, metavar="N",
                        help="Check that policy sentence N (starting at 1) is included")
    args = parser.parse_args()
    if (args.reference is None) != (args.answer is None):
        parser.error("Supply both --reference and --answer, or neither.")
    reference, answer = args.reference, args.answer
    if reference is None:
        reference = REFERENCE
        answer = " ".join(claim for claim, _ in CASES)

    policy = sentences(reference)
    if args.require is not None and not 1 <= args.require <= len(policy):
        parser.error("--require must identify an existing policy sentence.")

    for result in check(reference, answer):
        print(f"Claim: {result['claim']}")
        print(f"Verdict: {result['verdict']}")
        print(f"Word coverage: {result['word_coverage']:.0%}")
        print(f"Evidence: {result['evidence'] or '(none)'}")
        print(f"Reason: {result['reason']}\n")

    if args.require is not None:
        fact = policy[args.require - 1]
        # Reverse the comparison to look for the required fact in the answer.
        if check(answer, fact)[0]["verdict"] != "supported":
            print(f"Required fact missing or inconsistent: {fact}")


if __name__ == "__main__":
    main()
