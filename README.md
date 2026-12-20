# arxiv-equation-miner

Prototype equation–text dataset built from 50 random arXiv papers
(NLP project "Math understanding", WS 2026/27, exam ID 27).

The pipeline downloads LaTeX sources, extracts display equations, finds
symbols, their meanings and equation names (rule-based, no LLM), computes a
relation metric between equations, and tests the dataset with an LLM (RAG).

## Outputs (`data/processed/`)
| File | Content |
|---|---|
| `dataset_27.json` | 954 equations (equation, name, info, paper, field, symbols, audit trail) and 778 symbols (meanings per field, papers, audit trail) |
| `relations_27.json` | 100 equation pairs, `<id1>REL<id2>` → `metric` in [-1, 1] + audit trail |
| `test_protocol_27.json` | 12 manual LLM tests on OTHAWKI (6 questions, with and without dataset context) |

## Setup
```bash
uv sync                      # installs dependencies from pyproject.toml / uv.lock
```
Python 3.11+, main packages: `requests`, `numpy`, `sentence-transformers`.

## How to run
1. **Select papers** (50 papers, seed = 27 × 10 = 270):
   ```bash
   uv run python -m arxiv_equation_miner.select_papers
   ```
   Uses `export.arxiv.org` with a 15 s delay between requests, as asked in
   arXiv's robots.txt. Papers without LaTeX source or display equations are
   skipped and replaced by the next paper in the shuffled list.
   Saves `data/raw/*.tex` and `data/categories.json`.
2. **Run the notebooks in `notebooks/` in this order:**
   | Notebook | Step | Output |
   |---|---|---|
   | `extract_eq.ipynb` | remove comments, expand macros, extract equations + context | `data/interim/equations.json` |
   | `cxt_symbols.ipynb` | symbols, meanings, equation names (regex patterns) | `data/interim/equations_with_symbols.json`, `symbols.json` |
   | `relations.ipynb` | relation metric (MiniLM cosine + symbol Jaccard + field bonus, negative for opposite inequalities) | `data/processed/relations_27.json` |
   | `build_dataset.ipynb` | combine everything, build info text, statistics | `data/processed/dataset_27.json` |
   | `06_llm_test.ipynb` | retrieve top-5 equations per question, build prompts, save answers | `data/processed/test_protocol_27.json` |

## Rules followed
- No LLM is used to build the dataset. All extraction is rule-based. The only model is
  `all-MiniLM-L6-v2` (local sentence embeddings) for relations and retrieval.
- The LLM test was done **manually** on OTHAWKI (Qwen 4 35B, Websearch and
  DeepResearch off), with no API and no automation.
- Every step writes an **audit trail** into the JSON files.

## Known limitations
- `\def` macros are not expanded (only `\newcommand`).
- Max. 25 equations per paper. Lines of one `align` block share the same context.
- Only 19 % of symbols and 4 % of equations got a meaning or name from the text patterns.

## Author
Naveen, OTH Amberg-Weiden