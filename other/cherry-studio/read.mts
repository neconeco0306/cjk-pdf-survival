// Runs Cherry Studio's own extractPdfText on every PDF in a folder: read.mts PDF_TS PDFS
import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";
const [src, dir] = process.argv.slice(2), { extractPdfText } = await import(pathToFileURL(path.resolve(src)).href), want = JSON.parse(fs.readFileSync(path.join(dir, "expected.json"), "utf8")), CJK = /[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/g;
let bad = 0, all = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".pdf")).sort()) {
  const t = await extractPdfText(new Uint8Array(fs.readFileSync(path.join(dir, f))));
  if (f !== "control.pdf") { all++; bad += +!(t.match(CJK) || []).length; }
  process.stdout.write(`${f} | extractPdfText ${JSON.stringify(t)} | in the file ${JSON.stringify(want[f.slice(0, -4)]?.text ?? "")}\n`);
}
process.stdout.write(`no Chinese, Japanese or Korean left: ${bad} of ${all}\n`);
