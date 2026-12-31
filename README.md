# PDF Uploader

Uploads a folder of PDFs to a Drupal website in one command and gives you the web link for each file. No server access needed.

## Before you start

You need:

- [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs everything else, including Python 3.13
- A Drupal site prepared for uploads (**one-time setup by a site admin**, see [INSTALL.md](INSTALL.md#1-prepare-the-drupal-site))
- A Drupal username and password that can edit the page holding the PDFs

## Quick start

**1. Install**

```bash
git clone https://github.com/tdiprima/pdf_uploader.git
cd pdf_uploader
uv sync
```

**2. Add your settings**

```bash
cp -n .env.example .env
chmod 600 .env
```

Open `.env` and replace the sample values. Each one is explained in [INSTALL.md](INSTALL.md#3-configure).

**3. Preview.** This lists the files and uploads nothing:

```bash
uv run main.py --dry-run
```

**4. Upload**

```bash
uv run main.py
```

## Your results

Each file gets one line in the terminal:

```text
annual_report.pdf -> https://example.com/sites/default/files/annual_report_0.pdf
```

- **Use the printed link.** Drupal may rename a file if that name is already taken.
- The run succeeded if the log ends with `all uploads complete`.
- Lines starting with `{` are log messages. If something fails, read the `detail` text in the last one.

To save the links to a file:

```bash
uv run main.py > links.txt
```

## Watch out for

- **Uploads go straight to the live page.** To undo, remove files in Drupal.
- **One bad PDF stops the whole run** before anything uploads. Fix, rename, or remove it, then retry.
- **Simple filenames only:** unaccented letters, numbers, spaces, `.`, `_`, and `-`.
- **`.env` contains a password.** Never share or commit it.

**Did it fail partway?** Run the same command again. Files already uploaded are skipped.

## More help

- [INSTALL.md](INSTALL.md): Drupal setup, settings, and common problems
- [TECHNICAL.md](TECHNICAL.md): how it works, exit codes, limitations, and tests

[MIT License](LICENSE)
