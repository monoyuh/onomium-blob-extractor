# onomium-blob-extractor

Helpers for turning a stock MIUI/Lineage dump into `vendor/xiaomi` makefiles.

- `fix_vendor.py` — recovers blobs by basename and prunes `PRODUCT_COPY_FILES` entries whose
  sources are missing (fixes the "missing blob" build break after `extract-files.sh`).

Usage: run after `extract-files.sh`, pointing it at your AOSP root + vendor dir.
