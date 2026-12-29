// Cuts the PDF text function out of an app's own source, unchanged, and runs it: read.mjs APP SOURCE PDFS [cmaps]
import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";
const [app, src, dir, cmaps] = process.argv.slice(2), text = fs.readFileSync(src, "utf8"), CJK = /[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/g;
const cut = start => { const i = text.indexOf(start); if (i < 0) throw new Error("not found: " + start); return text.slice(i, text.indexOf("\n}", i) + 2) + "\n"; };   // a top-level function ends at the first "}" in column 0
const A = {
  librechat: { head: `import * as fs from "node:fs"; type TextItem = any;\n`, fns: ["export async function readPdfPages("], run: (m, p) => m.readPdfPages(p).then(x => x.join("\n")) },
  chatbox: { head: `import * as fs from "node:fs/promises"; const log = { info() {}, warn: console.error, error: console.error }, LOCAL_PARSER_MAX_PDF_FILE_SIZE = 1e9, LOCAL_PARSER_FILE_TOO_LARGE_ERROR = "size", LOCAL_PARSER_PDF_PASSWORD_PROTECTED_ERROR = "password";\n`, fns: ["async function loadPdfjs(", "function formatPdfPageMarker(", "export async function parsePdf("], run: (m, p) => m.parsePdf(p) },
  // big-AGI runs in the browser; here its import helper is replaced by the legacy build, which runs in Node
  "big-agi": { head: `type PdfTextResult = any; const dynamicImportPdfJs = () => import("pdfjs-dist/legacy/build/pdf.mjs");\n`, fns: ["export async function pdfToText(", "function isTextItem("], run: (m, p) => m.pdfToText(new Uint8Array(fs.readFileSync(p)).buffer, () => {}).then(x => x.text) },
}[app];
let code = A.head + A.fns.map(cut).join("\n"); if (cmaps) { const n = code; code = code.replace(/getDocument\(\{/, `getDocument({ cMapUrl: ${JSON.stringify(path.resolve("node_modules/pdfjs-dist/cmaps") + "/")}, cMapPacked: true, `); if (n === code) throw new Error("no getDocument call"); }
const out = path.resolve(`cut-${app}${cmaps ? "-cmaps" : ""}.mts`); fs.writeFileSync(out, code); const m = await import(pathToFileURL(out).href);
let bad = 0, all = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".pdf")).sort()) { const t = await A.run(m, path.join(dir, f)); if (f !== "control.pdf") { all++; bad += +!(t.match(CJK) || []).length; } process.stdout.write(`${f} | ${JSON.stringify(t)}\n`); }
process.stdout.write(`${app}${cmaps ? " with cMapUrl" : ""}: no Chinese, Japanese or Korean left in ${bad} of ${all}\n`); process.exit(0);
