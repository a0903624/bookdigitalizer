# book-digitizer

Turns a folder of scanned old-German book pages (or a scanned PDF) into a
single **searchable PDF**: original page images, with an invisible OCR text
layer behind them so you can search/copy text and it's indexable.

Handles Fraktur/blackletter as well as modern Antiqua German type.

## Option A — run locally (Python + tesseract)

Requirements: Python 3.10+, `tesseract-ocr` installed on your system
(`apt-get install tesseract-ocr poppler-utils` on Debian/Ubuntu,
`brew install tesseract poppler` on macOS).

```bash
pip install -r requirements.txt
./download_models.sh          # one-time: fetches high-accuracy deu + Fraktur models
python3 digitize_book.py --input ./scans --output book.pdf
```

## Option B — run in Docker (no local tesseract needed)

```bash
docker build -t book-digitizer .

# Put your scanned pages (or a scanned PDF) in ./scans, results land in ./scans too
docker run --rm -v "$(pwd)/scans:/data" book-digitizer \
    --input /data --output /data/book.pdf
```

## Usage

```bash
python3 digitize_book.py --input <folder-or-pdf> --output <result.pdf> [options]
```

| Flag       | Meaning                                                              | Default        |
|------------|-----------------------------------------------------------------------|----------------|
| `--input`  | Folder of page images (`page_001.jpg`, `page_002.jpg`, ...) **or** a scanned PDF | required |
| `--output` | Path for the resulting searchable PDF                                | required       |
| `--txt`    | Also write a plain-text transcript to this path                      | (none)         |
| `--lang`   | Tesseract language(s): `deu+Fraktur`, `deu`, `deu+Fraktur+eng`, ...   | `deu+Fraktur`  |
| `--dpi`    | DPI to assume if the scan lacks DPI metadata                         | `300`          |

**Naming your scans**: pages are processed in alphabetical order of
filename, so name them `page_001.jpg`, `page_002.jpg`, etc. (zero-padded) to
keep the book in the right order.

## Tips for better OCR accuracy

- **300 DPI or higher** scans give noticeably better results than lower-res phone photos.
- **Flat, evenly lit pages** — curved/shadowed page edges (common in tightly bound old books) confuse OCR badly.
- Decorative/ornamental drop-caps (like illuminated first letters) are frequently misread — this is normal and mostly affects chapter openings, not body text.
- Fraktur OCR accuracy is typically 70-90% depending on print condition and paper quality — enough for searching, not a substitute for proofreading if you need a publication-quality transcript.

## What this does NOT do

- It doesn't photograph/scan physical books — you still need a scanner or camera setup for that part.
- It doesn't fix OCR errors automatically. For a clean proofread transcript of a specific important page, it's often faster to just ask an LLM to read the page image directly (it handles Fraktur better than raw OCR for short passages).
