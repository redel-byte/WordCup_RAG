# Ragas evaluation protocol

## Benchmark and execution

Fifteen manually annotated English questions cover twelve answerable cases,
including multi-clause questions, and three outside-corpus cases. References
come from the regulations, not the answer generator. Gold clause annotations
identify expected evidence and are not exhaustive labels for every relevant
chunk. Review them with the PDF and expand to a held-out set before tuning.

Generate one answer per question and save the exact retrieved chunks used for
that answer. A second retrieval must not replace them during scoring. Persist
reference answers, context order, source metadata, distances, refusal status,
model names, Top-K, cutoff, PDF hash and Ragas version with every result.

Start with `wordcup-rag evaluate --retrieval-only`, then a three-case live smoke
run, then all fifteen cases. Run judge requests sequentially. Reports save after
every case, and errors remain visible. A provider failure is not a poor quality
score and must not be counted as zero.

## Metrics

| Metric | Principle/calculation | Required data | What it diagnoses |
|---|---|---|---|
| Context Precision | LLM judges relevance of each retrieved context against the question/reference; average precision rewards relevant passages appearing earlier. | Question, ordered contexts, reference, judge | Irrelevant passages and poor ranking |
| Context Recall | Fraction of factual statements in the reference attributable to the retrieved contexts. | Question, contexts, reference, judge | Missing evidence |
| Faithfulness | Fraction of generated factual statements supported by the contexts. | Question, response, contexts, judge | Possible unsupported claims/hallucinations |
| Answer Relevancy | Judge generates questions from the response; compare their embeddings with the original question, with a noncommittal-response penalty. | Question, response, judge, embeddings | Off-topic or indirect answers; not truthfulness |
| Answer Correctness | Default weighted combination: 0.75 statement-level factual F1 against reference + 0.25 semantic similarity. | Question, response, reference, judge, embeddings | Correctness and completeness relative to the reference |

The implementation uses modern Ragas ContextPrecision, ContextRecall,
Faithfulness, AnswerRelevancy and AnswerCorrectness. Keep the scoring weights,
model and package version fixed when comparing runs. Context metrics and
faithfulness normally range from 0 to 1; cosine-based components need not be
strictly nonnegative. No-claim responses can produce an undefined score.

Two additional **non-Ragas annotation diagnostics** require no judge:

- Annotated clause recall: fraction of expected clause IDs found in retrieval.
- Annotated chunk precision: fraction of returned chunks whose clause IDs occur
  in the expected list. This is a narrow gold-label diagnostic, not a complete
  semantic relevance estimate and not equivalent to Ragas Context Precision.

## Refusals and case review

Out-of-corpus cases have no gold evidence: do not report ordinary context recall
or answer-relevancy averages for them. Inspect whether they refuse without any
sources. Refused answerable cases are explicit false refusals; they are not
silently treated as good answers or removed from the case report. Summary tables
include scored/unscored counts. Nonanswerable/undefined scores remain null.

Review each case for retrieval misses, unsupported claims, false refusals,
answers outside the corpus, and incorrect references. Source-ID validation only
ensures citations came from retrieval. Confirm that cited passages actually
support the claims. Page ranges refer to the parent clause, so exact subchunk
page attribution remains a limitation.

## Current limitations

The development benchmark is small. Threshold and Top-K comparisons on it are
calibration, not held-out validation. A separate judge is preferable to judging a
model's own answers. Provider credentials/access, rate limits, structured-output
failures, reference omissions and embedding choice can affect results. No score
is invented when a judge is unavailable. Re-run the live evaluation once Groq
credentials are valid; the local health check returned HTTP 401.

References: https://docs.ragas.io/en/stable/ and the installed Ragas 0.4.4 source.
