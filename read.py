#!/usr/bin/env python3
"""read.py READER FILE  -> the text on stdout, whatever the library complains about on stderr"""
import subprocess, sys

def pypdf(p):
    import pypdf as m; return "\n".join(x.extract_text() for x in m.PdfReader(p).pages)
def pdfminer(p):
    from pdfminer.high_level import extract_text; return extract_text(p)
def pdfplumber(p):
    import pdfplumber as m
    with m.open(p) as d: return "\n".join(x.extract_text() or "" for x in d.pages)
def pymupdf(p):
    import pymupdf as m; return "\n".join(x.get_text() for x in m.open(p))
def pypdfium2(p):
    import pypdfium2 as m; return "\n".join(x.get_textpage().get_text_range() for x in m.PdfDocument(p))
def markitdown(p):
    from markitdown import MarkItDown; return MarkItDown().convert(p).text_content
def docling_parse(p):
    from docling_core.types.doc.page import TextCellUnit
    from docling_parse.pdf_parser import DoclingPdfParser
    return "\n".join(c.text for _, g in DoclingPdfParser().load(path_or_stream=p).iterate_pages() for c in g.iterate_cells(unit_type=TextCellUnit.LINE))
def pdftotext(p):
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", p, "-"], capture_output=True, text=True); sys.stderr.write(r.stderr)
    if r.returncode: sys.exit(r.returncode)
    return r.stdout

if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.stdout.write(globals()[sys.argv[1]](sys.argv[2]))
