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

# Run the offline workflow
.venv/bin/python -m jmpsa.jmpsa_runner_offline

# Normalise the local area13 parsed-detail records into a separate trial report
.venv/bin/python -m jmpsa.jmpsa_normalise_trial
```

Use `python -m jmpsa.<module>` rather than `python jmpsa/<module>.py` so Python resolves the `jmpsa` package imports correctly.

## Install dependencies

```bash
# Runtime dependencies
.venv/bin/python -m pip install -r requirements.txt

# Runtime and test dependencies
.venv/bin/python -m pip install -r requirements-dev.txt
```
