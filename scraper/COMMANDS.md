# Baiku scraper command cheat sheet

Run these commands from this folder:

```bash
cd /Users/tobiasbromet/code/Projects/baiku-spot/scraper
```

## Tests

```bash
# Run the normal test suite (LLM tests are skipped)
.venv/bin/python -m pytest

# Run one test file
.venv/bin/python -m pytest tests/test_jmpsa_normaliser.py

# Run one test by name
.venv/bin/python -m pytest tests/test_jmpsa_normaliser.py -k max_cc

# Run LLM tests (requires Ollama and the relevant local model)
.venv/bin/python -m pytest -m llm -v
```

## Run the scraper

```bash
# Run the live JMPSA scraper
.venv/bin/python -m jmpsa.jmpsa_runner

# Run live with a smaller total HTTP-request budget
.venv/bin/python -m jmpsa.jmpsa_runner --request-limit 10

# Run the offline workflow
.venv/bin/python -m jmpsa.jmpsa_runner_offline

# Normalise the local area13 parsed-detail records into a separate trial report
.venv/bin/python -m jmpsa.jmpsa_normalise_trial
```

Use `python -m jmpsa.<module>` rather than `python jmpsa/<module>.py` so Python resolves the `jmpsa` package imports correctly.

The live runner defaults to a maximum of 25 total HTTP requests. The initial
ward page, additional-results pages, failed attempts, and detail pages all
consume this shared budget. The offline runner uses saved ward HTML and makes
no HTTP requests.

## JMPSA detail pipeline

Fresh detail pages follow this order in the live workflow:

1. Fetch and cache the raw detail HTML.
2. Parse the detail page and save it under `output/jmpsa/parsed_details/area<id>/`.
3. Normalise the freshly parsed `detail_data` and save it under `output/jmpsa/normalised_details/area<id>/`.
4. Enrich the run's basic search records with cached parsed detail data.

Normalised detail files contain cleaned detail-page information plus the
record identifiers and fetch/parse timestamps. Enrichment remains a separate
run-level step: it combines basic search-result fields with detail-page data.

## Install dependencies

```bash
# Runtime dependencies
.venv/bin/python -m pip install -r requirements.txt

# Runtime and test dependencies
.venv/bin/python -m pip install -r requirements-dev.txt
```
