#!/usr/bin/env python3
"""Write the test PDFs and expected.json. Standard library only.

Every page has one line of Japanese, Chinese or Korean text and one line of plain ASCII
("Total 12,800"). Except in the control file, the fonts are named but not embedded.
"""
import json, os, struct, sys

JA, SC, TC, KO = "請求書 合計金額 株式会社", "发票 合计金额 有限公司", "發票 合計金額 有限公司", "청구서 합계 금액"
KANA = "せいきゅうしょ カタカナ"
ASCII = "Total 12,800"


def jis7(t): return b"".join(bytes(b & 0x7F for b in c.encode("euc_jp")) for c in t.replace(" ", "\u3000"))
def u16(t): return t.encode("utf-16-be")
def japan1(t):
    """character IDs of kana in Adobe-Japan1 (hiragana from 842, katakana from 925, space is 1)"""
    return b"".join((1 if c == " " else ord(c)-0x3041+842 if c < "\u30a0" else ord(c)-0x30A1+925).to_bytes(2, "big") for c in t)


def tiny_font(n):
    """a TrueType font with n empty glyphs, so the control file can embed a font without anyone's font data"""
    P = struct.pack
    t = {b"head": P(">IIIIHHQQhhhhHHhhh", 0x10000, 0x10000, 0, 0x5F0F3CF5, 0, 1000, 0, 0, 0, -137, 1000, 859, 0, 8, 2, 0, 0),
         b"hhea": P(">IhhhHhhhhhhhhhhhH", 0x10000, 859, -137, 0, 1000, 0, 0, 1000, 1, 0, 0, 0, 0, 0, 0, 0, n),
         b"maxp": P(">IH13H", 0x10000, n, *[0]*13), b"hmtx": P(">Hh", 1000, 0) * n, b"loca": P(">H", 0) * (n+1), b"glyf": b"\0\0\0\0"}
    out = P(">IHHHH", 0x10000, len(t), 64, 2, len(t)*16-64); at = 12 + 16*len(t); body = b""
    for k in sorted(t):
        d = t[k] + b"\0" * (-len(t[k]) % 4); out += k + P(">III", sum(P_ for (P_,) in struct.iter_unpack(">I", d)) & 0xFFFFFFFF, at+len(body), len(t[k])); body += d
    return out + body


GLYPHS = sorted(set(JA))                                   # the control file numbers its characters 1, 2, 3, ...
def numbered(t): return b"".join((GLYPHS.index(c)+1).to_bytes(2, "big") for c in t)


# name: (encoding, ordering, font, text, bytes, is the control: font embedded, ToUnicode present)
CASES = {
    "ja-90ms-RKSJ-H": ("90ms-RKSJ-H", "Japan1", "MS-Gothic", JA, JA.encode("cp932"), False),
    "ja-90msp-RKSJ-H": ("90msp-RKSJ-H", "Japan1", "MS-PGothic", JA, JA.encode("cp932"), False),
    "ja-90ms-RKSJ-V": ("90ms-RKSJ-V", "Japan1", "MS-Mincho", JA, JA.encode("cp932"), False),
    "ja-EUC-H": ("EUC-H", "Japan1", "Ryumin-Light", JA, JA.encode("euc_jp"), False),
    "ja-H": ("H", "Japan1", "Ryumin-Light", JA, jis7(JA), False),
    "ja-UniJIS-UCS2-H": ("UniJIS-UCS2-H", "Japan1", "HeiseiKakuGo-W5", JA, u16(JA), False),
    "ja-UniJIS-UTF16-H": ("UniJIS-UTF16-H", "Japan1", "KozMinPr6N-Regular", JA, u16(JA), False),
    "nonstandard-ja-Identity-H": ("Identity-H", "Japan1", "MS-Gothic", KANA, japan1(KANA), False),
    "zh-GBK-EUC-H": ("GBK-EUC-H", "GB1", "SimSun", SC, SC.encode("gbk"), False),
    "zh-GB-EUC-H": ("GB-EUC-H", "GB1", "STSong-Light", SC, SC.encode("gb2312"), False),
    "zh-UniGB-UCS2-H": ("UniGB-UCS2-H", "GB1", "STSong-Light", SC, u16(SC), False),
    "zh-UniGB-UTF16-H": ("UniGB-UTF16-H", "GB1", "SimHei", SC, u16(SC), False),
    "zh-ETen-B5-H": ("ETen-B5-H", "CNS1", "MingLiU", TC, TC.encode("big5"), False),
    "zh-UniCNS-UTF16-H": ("UniCNS-UTF16-H", "CNS1", "MSung-Light", TC, u16(TC), False),
    "ko-KSCms-UHC-H": ("KSCms-UHC-H", "Korea1", "Batang", KO, KO.encode("cp949"), False),
    "ko-KSC-EUC-H": ("KSC-EUC-H", "Korea1", "HYSMyeongJo-Medium", KO, KO.encode("euc_kr"), False),
    "ko-UniKS-UTF16-H": ("UniKS-UTF16-H", "Korea1", "HYGoThic-Medium", KO, u16(KO), False),
    "control": ("Identity-H", "Identity", "AAAAAA+Control", JA, numbered(JA), True),
}


def stream(b): return b"<</Length %d>>\nstream\n%s\nendstream" % (len(b), b)


def build(enc, order, font, text, raw, own):
    page = b"BT /F1 14 Tf 60 740 Td <" + raw.hex().encode() + b"> Tj ET\nBT /F2 14 Tf 60 60 Td (" + ASCII.encode() + b") Tj ET"
    sup = {"Japan1": 6, "GB1": 5, "CNS1": 6, "Korea1": 2}.get(order, 0)
    objs = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
            b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Contents 4 0 R/Resources<</Font<</F1 5 0 R/F2 8 0 R>>>>>>", stream(page),
            b"<</Type/Font/Subtype/Type0/BaseFont/%s/Encoding/%s/DescendantFonts[6 0 R]%s>>" % (font.encode(), enc.encode(), b"/ToUnicode 9 0 R" if own else b""),
            b"<</Type/Font/Subtype/CIDFontType2/BaseFont/%s/CIDSystemInfo<</Registry(Adobe)/Ordering(%s)/Supplement %d>>/FontDescriptor 7 0 R/DW 1000%s>>" % (font.encode(), order.encode(), sup, b"/CIDToGIDMap/Identity" if own else b""),
            b"<</Type/FontDescriptor/FontName/%s/Flags 4/FontBBox[0 -137 1000 859]/ItalicAngle 0/Ascent 859/Descent -137/CapHeight 700/StemV 80%s>>" % (font.encode(), b"/FontFile2 10 0 R" if own else b""),
            b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>"]
    if own:
        objs.append(stream(b"/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CIDSystemInfo\n<< /Registry (Adobe)\n/Ordering (UCS)\n/Supplement 0\n>> def\n/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n"
                           + b"%d beginbfchar\n" % len(GLYPHS) + b"".join(b"<%s> <%s>\n" % (numbered(c).hex().encode(), u16(c).hex().encode()) for c in GLYPHS) + b"endbfchar\nendcmap\nCMapName currentdict /CMap defineresource pop\nend\nend"))
        f = tiny_font(len(GLYPHS)+1); objs.append(b"<</Length %d/Length1 %d>>\nstream\n%s\nendstream" % (len(f), len(f), f))
    out, at = b"%PDF-1.5\n%\xe2\xe3\xcf\xd3\n", []
    for i, o in enumerate(objs, 1): at.append(len(out)); out += b"%d 0 obj\n%s\nendobj\n" % (i, o)
    n = len(objs)+1; x = len(out)
    return out + b"xref\n0 %d\n0000000000 65535 f \n" % n + b"".join(b"%010d 00000 n \n" % a for a in at) + b"trailer\n<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n" % (n, x)


def main(d):
    os.makedirs(d, exist_ok=True)
    for name, c in CASES.items():
        with open(os.path.join(d, name + ".pdf"), "wb") as f: f.write(build(*c))
    with open(os.path.join(d, "expected.json"), "w", encoding="utf-8") as f:
        json.dump({n: {"text": c[3], "encoding": c[0]} for n, c in CASES.items()}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "pdfs")
