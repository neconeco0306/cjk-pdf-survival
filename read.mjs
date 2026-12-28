// node read.mjs READER FILE -> the text on stdout, whatever the library complains about on stderr
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
for (const k of ["log", "warn", "info", "error"]) console[k] = (...a) => process.stderr.write(a.join(" ") + "\n");
const [reader, file] = process.argv.slice(2); const data = () => new Uint8Array(fs.readFileSync(file));
async function pdfjs(extra = {}) {
  const { getDocument } = await import("pdfjs-dist/legacy/build/pdf.mjs"); const d = await getDocument({ data: data(), ...extra }).promise; let t = "";
  for (let i = 1; i <= d.numPages; i++) t += (await (await d.getPage(i)).getTextContent()).items.map(x => x.str ?? "").join(" ") + "\n";
  return t;
}
const readers = {
  "pdfjs-default": () => pdfjs(),
  "pdfjs-cmaps": () => pdfjs({ cMapUrl: path.join(path.dirname(createRequire(import.meta.url).resolve("pdfjs-dist/package.json")), "cmaps") + "/", cMapPacked: true }),
  "unpdf": async () => (await (await import("unpdf")).extractText(data(), { mergePages: true })).text,
  "unpdf+pdfjs-dist": async () => (await (await import("unpdf")).extractText(data(), { mergePages: true })).text,
  "pdf2json": async () => {
    const m = await import("pdf2json"), P = m.default ?? m.PDFParser, p = new P(null, true);
    await new Promise((ok, no) => { p.on("pdfParser_dataReady", ok); p.on("pdfParser_dataError", e => no(e.parserError ?? e)); p.parseBuffer(fs.readFileSync(file)); });
    return p.getRawTextContent().replace(/^-+Page \(\d+\) Break-+$/gm, "");
  },
  "pdf-parse": async () => { const { PDFParse } = await import("pdf-parse"); const p = new PDFParse({ data: data() }); const r = await p.getText(); await p.destroy(); return r.text; },
};
const t = await readers[reader](); fs.writeSync(1, t); process.exit(0);
