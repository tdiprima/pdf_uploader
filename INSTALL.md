# Installation and configuration

[README](README.md) | [Technical details](TECHNICAL.md)

## 1. Prepare the Drupal site

A site admin does this once in the Drupal admin pages. No server access is needed.

1. At `/admin/modules`, enable the core modules **JSON:API** and **HTTP Basic Authentication**.
2. At `/admin/config/services/jsonapi`, choose **Accept all JSON:API create, read, update, and delete operations**.
3. Choose or create a content type with a **File** field, and set that field as follows:

   | Field setting | Value | Why |
   |---|---|---|
   | Allowed file extensions | Include `pdf` | Drupal rejects other types |
   | Allowed number of values | **Unlimited** | The tool refuses to run on a single-value field, where each upload would replace the last |
   | File directory | Blank | Puts files directly in `/sites/default/files/` |

   A fixed limit, such as 5, works until the field is full. Drupal then rejects further uploads.
4. Create or choose one node (page) of that type to hold the PDFs. Note its node ID.
5. Provide an account that can edit that node.

**Security:** step 2 allows writes through JSON:API across the whole site, not only for this tool. Drupal's user permissions still apply, so use a dedicated account with only the access it needs.

## 2. Install the tool

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.13 or newer. uv can download Python for you.

```bash
git clone https://github.com/tdiprima/pdf_uploader.git
cd pdf_uploader
uv sync
```

## 3. Configure

```bash
cp -n .env.example .env
chmod 600 .env
```

`cp -n` leaves an existing `.env` untouched. Edit `.env` with your values:

| Setting | Required | What to enter |
|---|---|---|
| `DRUPAL_BASE_URL` | Yes | Site address, such as `https://example.com`. Must be HTTPS |
| `DRUPAL_USER` | Yes | Drupal username |
| `DRUPAL_PASSWORD` | Yes | Password for that account |
| `DRUPAL_NODE_TYPE` | Yes | Content type machine name, such as `pdf_library` |
| `DRUPAL_NODE_ID` | Yes | ID of the node that holds the PDFs, such as `123` |
| `DRUPAL_FILE_FIELD` | Yes | File field machine name, such as `field_pdf` |
| `LOCAL_PDF_DIR` | No | Folder containing your PDFs. Default: the current folder |
| `DRUPAL_TIMEOUT_SECONDS` | No | Network timeout for each request. Default: `120` |
| `LOG_LEVEL` | No | `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL`. Default: `INFO` |

If you copied `.env.example`, **change or remove its sample `LOCAL_PDF_DIR`**. The placeholder folder does not exist, so the tool will stop.

### `.env` rules

- Run the tool from the folder that contains `.env`.
- Write one `KEY=value` per line. An `export ` prefix and surrounding quotes are optional.
- Comments need their own line, starting with `#`. A `#` after a value becomes part of the value.
- Values are literal: `$NAME` is not expanded.
- Variables already set in your shell override `.env`.
- The file must be UTF-8 and no larger than 64 KiB.
- Usernames and passwords can use Latin-1 characters only.

`.env` is git-ignored. The tool warns you if other users on the computer can access it.

## 4. Check the setup

```bash
uv run main.py --dry-run
```

You should see one filename per line. This checks your settings and PDFs but **does not contact Drupal**, so it cannot detect a wrong password or node ID.

For the first real upload, point `LOCAL_PDF_DIR` at a folder containing one PDF.

## Common problems

Look at the `detail` text in the last log line.

| Message | Fix |
|---|---|
| `Missing required environment variable` | Fill in that setting, and run from the folder containing `.env` |
| `LOCAL_PDF_DIR is not a directory` | Correct the folder path |
| `no pdf files found` | Check the folder. Subfolders and hidden files are ignored |
| `Not a PDF (bad header)` or `Empty file` | Replace or remove that file |
| `Unsupported filename` | Rename it using ASCII letters, digits, spaces, `.`, `_`, `-`. Start with a letter or digit; 240 characters maximum |
| `Expected exactly one node ... found 0` | Check the node type and ID, and that the account can view the node |
| `holds only one file` | Set the field's allowed number of values to Unlimited |
| `HTTP 401` or `HTTP 403` | Check the credentials, account permissions, and Drupal setup above |
