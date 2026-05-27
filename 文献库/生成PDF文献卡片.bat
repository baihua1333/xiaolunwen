@echo off
chcp 65001 >nul
cd /d "%~dp0"
python scripts\pdf_card_maker.py --all-directions --apply --enrich-existing --online-metadata
python scripts\scan_sources.py
python scripts\ingest_batch.py --all --apply-tags --rebuild-indexes
pause
