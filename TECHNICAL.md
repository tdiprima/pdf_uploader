# Technical details

[README](README.md) | [Installation and configuration](INSTALL.md)

## Command

```text
main.py [-h] [--dry-run]
```

`--dry-run` loads the configuration, validates local files, and prints one selected filename per line. It needs all required settings but makes no network calls. It therefore also lists files that a real run would skip as already uploaded.

## How a run works

1. Load `.env`, then validate all settings.
2. Validate every PDF in `LOCAL_PDF_DIR`. Any invalid file stops the run before network access.
3. Resolve the node ID to its UUID through JSON:API.
4. List the files already attached to the node, across all result pages.
5. Upload unmatched files one at a time, in sorted order. The run stops at the first failure.

Each upload streams to `POST /jsonapi/node/{type}/{uuid}/{field}`, which attaches the file to the node immediately. Attached files are permanent, so Drupal's cron cleanup does not remove them.

## Code layout

| File | Role |
|---|---|
| `main.py` | CLI, logging, run sequence, exit codes |
| `config.py` | Settings validation |
| `env_file.py` | `.env` parsing |
| `pdf_files.py` | Local file discovery and validation; no network access |
| `reconcile.py` | Matches local files to those already on the node |
| `drupal_jsonapi.py` | All HTTP requests and response validation |

The only direct dependency is `requests`, pinned in `pyproject.toml`. `uv.lock` pins the full set.

## File selection

- Only files directly inside the folder are considered.
- Names must end in `.pdf` (any case). Hidden files and other extensions are skipped.
- Files must be non-empty and begin with `%PDF-`. This does not prove the rest of the PDF is intact.
- Filenames must start with an ASCII letter or digit; use only ASCII letters, digits, spaces, `.`, `_`, and `-`; and be at most 240 characters. The name travels in an HTTP header, and Drupal may add a suffix.
- Files are checked again when opened for upload, to catch changes made after the scan.

## Reruns and duplicates

A local file is skipped when an attached file has:

- the **same name**, ignoring case, or Drupal's renamed form (`x.pdf` becomes `x_0.pdf`); and
- the **same size in bytes**.

Each attached file can match only one local file. Exact names are matched before renamed ones, so a remote `x_0.pdf` goes to a local `x_0.pdf` before `x.pdf` if the sizes match.

After a timeout or HTTP 5xx error, Drupal may or may not have stored the file. A rerun checks the node and skips the file if it is there.

## Output

| Stream | Content |
|---|---|
| stdout | `<local name> -> <URL>` for uploaded and skipped files, or filenames in a dry run |
| stderr | One JSON log object per line |

Useful `event` values: `files_selected`, `upload_complete`, `upload_skipped`, `no_files`, and `done`. The `done` event includes `count`, `uploaded`, and `skipped`.

`LOG_LEVEL` takes effect after `.env` is read, so the `env_file_loaded` message appears even at stricter levels.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Success, or no PDFs found |
| 2 | Invalid configuration, unreadable `.env`, or invalid command-line arguments |
| 3 | Invalid PDF or unsupported filename |
| 4 | Drupal request failed or returned an unexpected response |
| 5 | Local file or folder could not be read |

## Limitations

- A changed PDF with the same name and exact size is treated as already uploaded.
- A changed PDF with a different size is uploaded as an additional file; the old one stays.
- Two simultaneous runs against the same node can upload duplicates.
- There is no automatic retry, deletion, or replacement.
- Authentication is HTTP Basic only, and the site must use HTTPS.

## Tests

The tests use `unittest` and do not contact a Drupal site:

```bash
uv run python -m unittest discover -s tests -t .
```
