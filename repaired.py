#!/usr/bin/env python3
"""Run cjk-pdf-repair (checked out in ./cjk-pdf-repair) on every PDF in pdfs/ and put the results in pdfs-repaired/"""
import json, os, shutil, sys
sys.path.insert(0, "cjk-pdf-repair"); import cjk_pdf_repair
os.makedirs("pdfs-repaired", exist_ok=True)
for name in json.load(open("pdfs/expected.json", encoding="utf-8")):
    src, dst = f"pdfs/{name}.pdf", f"pdfs-repaired/{name}.pdf"
    if not cjk_pdf_repair.repair(src, dst): shutil.copy(src, dst)          # nothing to repair, such as the control file
