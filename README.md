# GroundCheck

A small, offline Python tool that checks answer claims against a reference. It uses deterministic rules and the standard library only. Python 3.10 or newer is required.

## Run

From the project directory:

```sh
python3 cli.py examples/library/reference.txt examples/library/answer.txt
python3 -m unittest discover -v
```

The CLI reads two UTF-8 text files and prints a JSON array. Each record contains the claim, verdict, original reference sentences as evidence, an explanation, and a coverage score. The Python entry point is `checker.check(reference, answer)`.

## Rules

1. Split text into sentences at newlines or sentence punctuation followed by whitespace. Split simple coordinated clauses when the subject and verb can be identified.
2. Compare normalized words and a small set of subject, verb and complement patterns. Preserve the original reference wording for evidence.
3. Mark a claim SUPPORTED when the reference states the same words or explicitly supports every recognized component. Mark it PARTIAL when at least one component is explicitly supported and another remains unverified.
4. Mark a claim CONTRADICTED when an aligned subject and verb have opposite polarity with the same complement, or an aligned numeric pattern differs with the surrounding words unchanged. Numeric rules cover simple opening, closing, expansion years and counts after has, have, employs or employ. The rules exclude some bounds and qualifiers.
5. Otherwise mark it UNSUPPORTED. The explanation distinguishes no shared content words from relevant words that provide insufficient evidence.

Coverage is the fraction of distinct claim content words found in the returned evidence, after removing a small list of common words. It is a transparency measure only. Even coverage of 1 can accompany an UNSUPPORTED verdict.

## Examples

The three original cases are in `examples/library`, `examples/garden`, and `examples/museum`. Each contains a reference and an answer. The tests assert their expected verdicts and compare CLI output with the Python API.

## Limitations

This is a narrow rule-based checker. It cannot reliably interpret paraphrases, pronouns, complex negation, implied facts, arbitrary clause structures, or evidence spread across sentences. Sentence splitting can mishandle abbreviations and wrapped lines. Numeric differences may be legitimate in contexts the rules cannot recognize. Identical names can refer to different entities, and conflicting statements in the reference can produce misleading verdicts. Exact word matching can also lose meaningful punctuation or formatting. Review verdicts for these cases against the original text.

The tests cover direct support, partial evidence, contradictions, missing and insufficient evidence, mismatched subjects and contexts, overlap without support, deterministic output, and the three examples.
