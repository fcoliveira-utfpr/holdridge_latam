# LaTeX submission files (Elsevier CAS template, cas-sc v2.4)

- `main.tex` — manuscript; `supplementary.tex` — Supporting Information; `response.tex` — response to the reviewers.
- The Markdown files remain the source of the text: `../manuscript_v2.md`, `../supporting_information.md`,
  `../review_round1/response_round1.md`. Front matter (authors, highlights) is edited in `main.tex`.
- Regenerate after editing the Markdown:
  1. `python3 tools/refs2bib.py` (reference lists -> `refs.bib`; full author lists from Crossref/DataCite)
  2. `PANDOC=/path/to/pandoc python3 tools/md2tex.py` (bodies -> `generated/`, abstract and keywords pasted into the wrappers)
  3. `latexmk -pdf main.tex supplementary.tex response.tex`
- Red `[INSERIR ...]`/`[PENDENTE ...]` marks are open placeholders.
