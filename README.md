# Grounded checker

Check an English support answer against a policy, one sentence at a time.
Python 3.9+ with no dependencies, network access or API keys required.

## Run

From the repository root, run the three examples with one command.

    python checker.py

```text
Claim: Customers can return products within 30 days of purchase.
Verdict: supported
Word coverage: 100%
Evidence: Customers can return products within 30 days of purchase.
Reason: Enough words match and no conflict was detected.

Claim: Shipping fees are covered.
Verdict: unsupported
Word coverage: 100%
Evidence: Shipping fees are not covered.
Reason: Negation conflict.

Claim: Customers can return products within 60 days of purchase.
Verdict: partial
Word coverage: 100%
Evidence: Customers can return products within 30 days of purchase.
Reason: Number mismatch (claim 60, evidence 30).
```

Check custom text or run the tests.

    python checker.py --reference "Returns accepted within 30 days." --answer "Returns accepted within 60 days."
    python -m unittest -v

Use your Python executable in place of python if necessary.
The examples cover a correct return window, a reversed shipping exclusion
and an incorrect return window. Expect supported, unsupported and partial.

## Check a required fact

    python checker.py --require 3

This flags the missing refund method in the demo. With custom text, N in
--require N selects the Nth reference sentence, counting from 1. The checker
looks for that sentence in the answer using the same rules in reverse.
It warns if no answer sentence supports it. You choose which fact matters.
The warning is independent of the claim verdicts.

## How it works

Import check(reference, answer) from checker to get a list of dictionaries
with claim, verdict, word_coverage (0 to 1), evidence and reason.

1. Split at line breaks or whitespace after a period, question mark or exclamation mark.
2. Lowercase, remove common filler words and normalize a small list of word forms.
   For example, returns and returned become return. Track numbers and negation separately.
3. Compare each claim with each policy sentence. Word coverage is the fraction
   of unique claim terms found in that sentence. An empty term set gets zero.
   Pick the highest coverage, breaking ties by stronger verdict, then document order.
4. Below 50% is unsupported. Otherwise a negation conflict is unsupported.
   A claim number absent from the evidence makes the claim partial.
   Remaining matches below 80% are partial. The rest are supported.

Word coverage measures overlap. Even 100% can accompany a contradiction.

## Where it gets things wrong

Synonyms outside the word list can be missed. Abbreviations can split sentences
incorrectly. A sentence with multiple facts gets one verdict. The checker
cannot combine evidence across sentences or tell which phrase a negation
modifies. Numbers are compared as sets, so swapped amounts can pass.
The 80% threshold can hide a critical missing qualifier, including in a
required fact. Review the evidence before relying on a verdict.

## With more time

I would pair each number with its unit and policy term so that swapping
a shipping deadline and a return deadline would trigger a warning.
