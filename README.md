![ProcureRAG — synthetic procurement clause retrieval](docs/hero.svg)

# ProcureRAG showcase

**Find the clause. Read the source.**

A local, synthetic-only showcase of procurement clause retrieval: split fictional agreements into source-preserving chunks, rank candidate excerpts by BM25, then report the exact source character ranges to support human review.

`Python 3.11+` · `BM25` · `Standard library only` · `JSON / HTML`

**Project owner and maintainer:** Nikhil Susheel Mathew · [GitHub](https://github.com/NikzHangsOut)

**Development:** AI-assisted development under the project owner’s direction. Initial implementation generated with AI and subsequently reviewed, sanitised and validated for this showcase. This is a narrowly scoped demonstration, not an independently authored research contribution or production system.

## Explore the workflow

| Chunk | Rank | Review |
| :--- | :--- | :--- |
| Segment fictional text by paragraph/sentence or overlapping character windows. | Score keyword-expanded clause queries with local BM25. | Inspect candidate excerpts, exact offsets and lexical scores in JSON or a locally generated HTML report. |

```mermaid
flowchart LR
    A["Bundled synthetic agreement"] --> B["Offset-preserving chunks"]
    C["Generic clause categories"] --> D["BM25 ranking"]
    B --> D
    D --> E["Source match check"]
    E --> F["Candidate evidence report"]
    F --> G["Human review"]
```

## Run the demo

From the repository root (Python 3.11 or newer; no dependency download needed):

```bash
PYTHONPATH=src python -m procurerag --fixture agreement_a --category "Cap On Liability"
PYTHONPATH=src python -m procurerag --fixture agreement_b --category "Insurance" --format html --output demo.html
PYTHONPATH=src python -m unittest discover -s tests -v
```

Open the generated `demo.html` in your browser. The CLI supports two bundled fictional agreements, fourteen generic clause categories, fixed or sentence-aware chunking, and one to five candidates per category. It does not accept file uploads or downloaded contracts.

## Trust boundaries

- Exact zero-based character offsets are checked against the original fictional source. This is a text integrity check, not an assurance of meaning, enforceability or legal risk.
- BM25 is a lexical ranking heuristic. A candidate may be irrelevant or misleading; a missing candidate is not proof that a clause is absent. Scores are not calibrated confidence probabilities.
- This public showcase excludes unpublished scientific papers, real contracts, model checkpoints, corpus downloads, prior experiment results and private notes. Dense retrieval, extractive QA, NLI and research benchmarks from the original project were deliberately excluded and are not claimed as tested.
- No external AI APIs, hosted databases, inference downloads or network services are required for the showcased workflow. Do not use this demonstration with real or confidential agreements, and do not treat it as legal advice.

## Source layout

```
src/procurerag/        # category queries, slicing, BM25, evidence CLI
  fixtures/           # two newly written fictional demonstration texts
tests/                 # deterministic unit and CLI smoke checks
docs/hero.svg          # self-contained project visual
```

See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The MIT license covers the included code; no external datasets or model weights are redistributed.
