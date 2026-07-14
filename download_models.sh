#!/usr/bin/env bash
# Downloads Tesseract's high-accuracy LSTM models for German and Fraktur
# (blackletter) text into ./tessdata_hq, alongside digitize_book.py.
#
# These "tessdata_best" models are noticeably more accurate than the ones
# apt/tesseract-ocr-deu/tesseract-ocr-frk ship by default, especially for
# Fraktur.

set -euo pipefail
cd "$(dirname "$0")"

mkdir -p tessdata_hq/configs
BASE_URL="https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main"

echo "Downloading deu.traineddata (modern German Antiqua)..."
curl -sSL -o tessdata_hq/deu.traineddata "$BASE_URL/deu.traineddata"

echo "Downloading Fraktur.traineddata (German blackletter/Fraktur)..."
curl -sSL -o tessdata_hq/Fraktur.traineddata "$BASE_URL/script/Fraktur.traineddata"

echo "Downloading eng.traineddata (in case of mixed-language pages)..."
curl -sSL -o tessdata_hq/eng.traineddata "$BASE_URL/eng.traineddata"

# tesseract needs the "configs/pdf" config file present in the tessdata dir
# used to produce searchable PDFs. Copy it from the system install.
SYS_TESSDATA=$(dirname "$(find / -name 'eng.traineddata' -path '*/tessdata/*' 2>/dev/null | grep -v tessdata_hq | head -1)")
if [ -d "$SYS_TESSDATA/configs" ]; then
    cp -r "$SYS_TESSDATA/configs" tessdata_hq/
else
    echo "WARNING: could not find system tessdata configs directory."
    echo "Install tesseract-ocr first (apt-get install tesseract-ocr), then re-run this script."
fi

echo "Done. Models are in ./tessdata_hq"
