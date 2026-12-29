// Runs LobeHub's own two PDF loaders on every PDF in a folder: read.mts LOBEHUB_CHECKOUT PDFS
import fs from "node:fs"; import path from "node:path"; import { pathToFileURL } from "node:url";
const [lobe, dir] = process.argv.slice(2), load = (p: string) => import(pathToFileURL(path.resolve(lobe, p)).href), want = JSON.parse(fs.readFileSync(path.join(dir, "expected.json"), "utf8"));
for (const k of ["log", "warn", "info"] as const) { const old = console[k]; console[k] = (...a: any[]) => old(...a.map(x => String(x).slice(0, 200))); }
const { PdfLoader: File } = await load("packages/file-loaders/src/loaders/pdf/index.ts"), { PdfLoader: Know } = await load("src/libs/document-loaders/loaders/pdf/index.ts"), CJK = /[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/g;
const count = { file: 0, knowledge: 0 }; let all = 0;
for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".pdf")).sort()) {
  const p = path.join(dir, f), pages = await new File().loadPages(p), chunks = await Know(new Blob([fs.readFileSync(p)]));
  const a = pages.map((x: any) => x.pageContent).join("\n"), b = chunks.map((x: any) => x.pageContent).join("\n"), bad = (t: string) => !(t.match(CJK) || []).length;
  if (f !== "control.pdf") { all++; count.file += +bad(a); count.knowledge += +bad(b); }
  process.stdout.write(`${f} | file loader ${JSON.stringify(a)} | error ${pages[0]?.metadata?.error ?? "none"} | knowledge base ${JSON.stringify(b)} | in the file ${JSON.stringify(want[f.slice(0, -4)]?.text ?? "")}\n`);
}
process.stdout.write(`no Chinese, Japanese or Korean left: file loader ${count.file} of ${all}, knowledge base ${count.knowledge} of ${all}\n`);
