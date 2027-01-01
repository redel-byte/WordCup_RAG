# RAG evaluation

Configuration:
```json
{
  "created_at": "2027-01-01T19:00:50.172826+00:00",
  "ragas_version": "0.4.4",
  "collection_name": "fifa_regulations_clauses_cosine_v2",
  "distance": "cosine",
  "pdf_sha256": "bad4ea83cf1f51055598b0c12c3dab280a78777e08a623b9e9098508b4ecc8d9",
  "embedding_model": "BAAI/bge-small-en-v1.5",
  "dataset_sha256": "d5fdb442ee258e06d93817b59666f81cc92f0261435e854fac662c1fa655e66c",
  "generation_model": "openai/gpt-oss-20b",
  "judge_model": "openai/gpt-oss-20b",
  "top_k": 5,
  "max_cosine_distance": 0.25,
  "judge_metrics_requested": false,
  "retrieval_only": true,
  "case_count": 15
}
```

Null means unavailable or not applicable; it is not a score of zero.

| Metric | Mean | Scored cases | Unscored cases |
|---|---:|---:|---:|
| context_precision | unavailable | 0 | 15 |
| context_recall | unavailable | 0 | 15 |
| faithfulness | unavailable | 0 | 15 |
| answer_relevancy | unavailable | 0 | 15 |
| answer_correctness | unavailable | 0 | 15 |
| annotated_clause_recall | 0.903 | 12 | 3 |
| annotated_chunk_precision | 0.397 | 12 | 3 |

## Per-case inspection

### Case 1: How often is the FIFA World Cup held?
Expected answer: Every four years.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"paragraph_number": "1.2", "page": 8, "article_number": 1, "source": "FWC26regulationsEN.pdf", "chunk_index": 0, "article_title": "ARTICLE 1: FIFA WORLD CUP\u2122", "page_end": 8, "token_count": 40}, {"article_number": 1, "source": "FWC26regulationsEN.pdf", "page": 8, "paragraph_number": "1.5", "chunk_index": 0, "article_title": "ARTICLE 1: FIFA WORLD CUP\u2122", "token_count": 37, "page_end": 8}, {"article_number": 11, "token_count": 58, "page": 20, "article_title": "ARTICLE 11: NUMBER OF TEAMS", "source": "FWC26regulationsEN.pdf", "paragraph_number": "11.1", "chunk_index": 0, "page_end": 20}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 2: Is participation in the FIFA World Cup free of charge?
Expected answer: Yes, participation is free of charge.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"article_number": 1, "token_count": 23, "page": 8, "article_title": "ARTICLE 1: FIFA WORLD CUP\u2122", "page_end": 8, "chunk_index": 0, "paragraph_number": "1.3", "source": "FWC26regulationsEN.pdf"}, {"article_title": "ARTICLE 6: WITHDRAWAL, UNPLAYED MATCHES,\nABANDONED MATCHES AND REPLACEMENT", "token_count": 71, "page": 14, "page_end": 14, "chunk_index": 0, "article_number": 6, "paragraph_number": "6.7", "source": "FWC26regulationsEN.pdf"}, {"token_count": 119, "article_title": "ARTICLE 6: WITHDRAWAL, UNPLAYED MATCHES,\nABANDONED MATCHES AND REPLACEMENT", "page_end": 13, "page": 13, "source": "FWC26regulationsEN.pdf", "chunk_index": 0, "paragraph_number": "6.4", "article_number": 6}, {"article_number": 38, "paragraph_number": "unnumbered", "source": "FWC26regulationsEN.pdf", "page_end": 59, "token_count": 369, "chunk_index": 0, "page": 59, "article_title": "ARTICLE 38: COSTS BORNE BY FIFA"}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 3: How many teams participate in the final competition?
Expected answer: 48 teams.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"page_end": 21, "page": 21, "token_count": 31, "source": "FWC26regulationsEN.pdf", "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "paragraph_number": "12.2", "chunk_index": 0, "article_number": 12}, {"article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "page": 23, "token_count": 41, "paragraph_number": "12.5", "source": "FWC26regulationsEN.pdf", "article_number": 12, "page_end": 23, "chunk_index": 0}, {"page_end": 21, "paragraph_number": "12.1", "token_count": 57, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "page": 21, "article_number": 12, "source": "FWC26regulationsEN.pdf", "chunk_index": 0}, {"article_number": 11, "source": "FWC26regulationsEN.pdf", "token_count": 48, "article_title": "ARTICLE 11: NUMBER OF TEAMS", "page": 20, "chunk_index": 0, "paragraph_number": "11.2", "page_end": 20}, {"chunk_index": 0, "paragraph_number": "11.1", "page": 20, "article_number": 11, "source": "FWC26regulationsEN.pdf", "article_title": "ARTICLE 11: NUMBER OF TEAMS", "page_end": 20, "token_count": 58}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 4: How many groups are formed during the group stage?
Expected answer: 12 groups of four teams each.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"page": 21, "page_end": 21, "source": "FWC26regulationsEN.pdf", "token_count": 31, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "paragraph_number": "12.2", "chunk_index": 0, "article_number": 12}, {"article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 41, "source": "FWC26regulationsEN.pdf", "paragraph_number": "12.5", "article_number": 12, "page": 23, "page_end": 23, "chunk_index": 0}, {"article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 57, "source": "FWC26regulationsEN.pdf", "page_end": 21, "article_number": 12, "paragraph_number": "12.1", "chunk_index": 0, "page": 21}, {"source": "FWC26regulationsEN.pdf", "page": 23, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 379, "article_number": 12, "chunk_index": 0, "page_end": 24, "paragraph_number": "12.6"}, {"source": "FWC26regulationsEN.pdf", "chunk_index": 0, "page": 22, "token_count": 382, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "article_number": 12, "paragraph_number": "12.4", "page_end": 22}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 5: How long is extra time in a knockout match?
Expected answer: 30 minutes, split into two 15-minute periods.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"paragraph_number": "14.1", "token_count": 90, "article_title": "ARTICLE 14: EXTRA TIME AND PENALTIES (PENALTY\nSHOOT\u2011OUT)", "page": 28, "chunk_index": 0, "page_end": 28, "source": "FWC26regulationsEN.pdf", "article_number": 14}, {"page_end": 56, "chunk_index": 0, "page": 56, "source": "FWC26regulationsEN.pdf", "article_number": 36, "token_count": 26, "paragraph_number": "36.9", "article_title": "ARTICLE 36: LAWS OF THE GAME"}, {"source": "FWC26regulationsEN.pdf", "article_number": 36, "page": 56, "page_end": 56, "token_count": 76, "chunk_index": 0, "article_title": "ARTICLE 36: LAWS OF THE GAME", "paragraph_number": "36.5"}, {"article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 199, "article_number": 12, "page_end": 22, "page": 22, "paragraph_number": "12.4", "source": "FWC26regulationsEN.pdf", "chunk_index": 1}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 6: What happens if a knockout match remains tied after extra time?
Expected answer: A penalty shoot-out determines the winner according to the Laws of the Game.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"token_count": 90, "page": 28, "article_title": "ARTICLE 14: EXTRA TIME AND PENALTIES (PENALTY\nSHOOT\u2011OUT)", "source": "FWC26regulationsEN.pdf", "page_end": 28, "chunk_index": 0, "article_number": 14, "paragraph_number": "14.1"}, {"page": 28, "page_end": 28, "token_count": 59, "chunk_index": 0, "article_number": 14, "paragraph_number": "14.2", "article_title": "ARTICLE 14: EXTRA TIME AND PENALTIES (PENALTY\nSHOOT\u2011OUT)", "source": "FWC26regulationsEN.pdf"}, {"token_count": 26, "chunk_index": 0, "source": "FWC26regulationsEN.pdf", "paragraph_number": "36.9", "page": 56, "page_end": 56, "article_number": 36, "article_title": "ARTICLE 36: LAWS OF THE GAME"}, {"page_end": 56, "paragraph_number": "36.5", "source": "FWC26regulationsEN.pdf", "page": 56, "token_count": 76, "article_title": "ARTICLE 36: LAWS OF THE GAME", "article_number": 36, "chunk_index": 0}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 7: Which teams qualify for the round of 32 from the group stage?
Expected answer: The first- and second-placed teams in each group and the eight highest-ranked third-placed teams qualify.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"paragraph_number": "12.5", "article_number": 12, "source": "FWC26regulationsEN.pdf", "page": 23, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 41, "page_end": 23, "chunk_index": 0}, {"source": "FWC26regulationsEN.pdf", "article_number": 12, "page": 23, "paragraph_number": "12.6", "chunk_index": 0, "page_end": 24, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 379}, {"article_number": 12, "paragraph_number": "12.7", "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "chunk_index": 0, "source": "FWC26regulationsEN.pdf", "page": 24, "page_end": 24, "token_count": 347}, {"chunk_index": 0, "paragraph_number": "12.8", "page_end": 25, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "article_number": 12, "token_count": 197, "source": "FWC26regulationsEN.pdf", "page": 25}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 8: How are disciplinary infringements handled?
Expected answer: They are handled under the FIFA Disciplinary Code in force and relevant circulars and directives.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"page": 16, "article_title": "ARTICLE 7: DISCIPLINARY MATTERS", "article_number": 7, "chunk_index": 0, "page_end": 16, "token_count": 50, "paragraph_number": "7.1", "source": "FWC26regulationsEN.pdf"}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 9: Can participating member associations take competition disputes to ordinary courts?
Expected answer: No. FIFA has exclusive jurisdiction. After exhausting internal FIFA channels, the sole legal recourse is the Court of Arbitration for Sport, unless excluded by the FIFA Statutes or applicable FIFA regulations.
Response: unavailable
Refused: None; answerable: True
Inspection flags: retrieval_missed_gold_clauses
Retrieved PDF references: [{"page_end": 16, "paragraph_number": "8.2", "chunk_index": 0, "article_number": 8, "token_count": 43, "article_title": "ARTICLE 8: DISPUTE RESOLUTION", "page": 16, "source": "FWC26regulationsEN.pdf"}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 10: Who organises the preliminary competition?
Expected answer: FIFA, in collaboration with the confederations.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"article_number": 2, "token_count": 42, "article_title": "ARTICLE 2: PRELIMINARY COMPETITION", "page": 9, "chunk_index": 0, "page_end": 9, "paragraph_number": "2.1", "source": "FWC26regulationsEN.pdf"}, {"page": 9, "token_count": 79, "chunk_index": 0, "page_end": 9, "source": "FWC26regulationsEN.pdf", "paragraph_number": "2.2", "article_number": 2, "article_title": "ARTICLE 2: PRELIMINARY COMPETITION"}, {"article_number": 2, "source": "FWC26regulationsEN.pdf", "page": 9, "paragraph_number": "2.4", "article_title": "ARTICLE 2: PRELIMINARY COMPETITION", "page_end": 9, "token_count": 171, "chunk_index": 0}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 11: What are the two stages of the FIFA World Cup, and who organises the preliminary stage?
Expected answer: The preliminary competition and the final competition. FIFA organises the preliminary competition in collaboration with the confederations.
Response: unavailable
Refused: None; answerable: True
Inspection flags: none detected automatically
Retrieved PDF references: [{"article_number": 1, "article_title": "ARTICLE 1: FIFA WORLD CUP\u2122", "page_end": 8, "source": "FWC26regulationsEN.pdf", "page": 8, "token_count": 28, "paragraph_number": "1.4", "chunk_index": 0}, {"page_end": 9, "token_count": 42, "paragraph_number": "2.1", "article_number": 2, "article_title": "ARTICLE 2: PRELIMINARY COMPETITION", "page": 9, "chunk_index": 0, "source": "FWC26regulationsEN.pdf"}, {"article_title": "ARTICLE 2: PRELIMINARY COMPETITION", "source": "FWC26regulationsEN.pdf", "page": 9, "token_count": 83, "paragraph_number": "2.3", "chunk_index": 0, "page_end": 9, "article_number": 2}, {"source": "FWC26regulationsEN.pdf", "token_count": 27, "paragraph_number": "1.1", "page_end": 8, "chunk_index": 0, "article_number": 1, "article_title": "ARTICLE 1: FIFA WORLD CUP\u2122", "page": 8}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 12: How does a third-placed team advance to the knockout stage, and how is a tied knockout match resolved?
Expected answer: A third-placed team must be among the eight best third-placed teams. If a knockout match is tied after normal time, two 15-minute periods of extra time are played; if still tied, a penalty shoot-out determines the winner.
Response: unavailable
Refused: None; answerable: True
Inspection flags: retrieval_missed_gold_clauses
Retrieved PDF references: [{"source": "FWC26regulationsEN.pdf", "page": 25, "token_count": 82, "page_end": 25, "paragraph_number": "12.10", "chunk_index": 0, "article_number": 12, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES"}, {"page_end": 24, "article_number": 12, "page": 23, "token_count": 299, "paragraph_number": "12.6", "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "source": "FWC26regulationsEN.pdf", "chunk_index": 1}, {"page": 21, "paragraph_number": "12.1", "source": "FWC26regulationsEN.pdf", "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 57, "page_end": 21, "article_number": 12, "chunk_index": 0}, {"source": "FWC26regulationsEN.pdf", "chunk_index": 0, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "page_end": 22, "page": 22, "paragraph_number": "12.4", "article_number": 12, "token_count": 382}, {"page_end": 23, "article_number": 12, "paragraph_number": "12.5", "source": "FWC26regulationsEN.pdf", "page": 23, "chunk_index": 0, "article_title": "ARTICLE 12: GROUP AND KNOCKOUT STAGES", "token_count": 41}]
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 13: Who will win the FIFA World Cup 2030?
Expected answer: I cannot answer based on the provided regulations.
Response: unavailable
Refused: None; answerable: False
Inspection flags: none detected automatically
Retrieved PDF references: []
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 14: What is Lionel Messi's annual club salary?
Expected answer: I cannot answer based on the provided regulations.
Response: unavailable
Refused: None; answerable: False
Inspection flags: none detected automatically
Retrieved PDF references: []
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

### Case 15: What is the weather forecast for the opening match?
Expected answer: I cannot answer based on the provided regulations.
Response: unavailable
Refused: None; answerable: False
Inspection flags: none detected automatically
Retrieved PDF references: []
Metric availability/errors: {"context_precision": "disabled: retrieval-only run", "context_recall": "disabled: retrieval-only run", "faithfulness": "disabled: retrieval-only run", "answer_relevancy": "disabled: retrieval-only run", "answer_correctness": "disabled: retrieval-only run"}

## Limits and next steps
- This small benchmark is diagnostic, not an unbiased estimate of general performance.
- Gold answers and clause/page annotations require human review against the PDF.
- Ragas uses an LLM judge; schema failures, rate limits and provider access can leave scores unavailable.
- The same model may generate and judge answers; use RAGAS_JUDGE_MODEL for a separate judge and compare judgments.
- Refusal cases are analyzed separately; ordinary retrieval/relevancy metrics are not meaningful for them.
- A source-ID check verifies provenance, not whether a passage truly entails a claim. Review flagged cases manually.
- Page ranges are inherited from parent clauses, not exact subchunk localization.
- Similarity/threshold tuning on these cases is development calibration; add held-out cases before claiming generalization.
