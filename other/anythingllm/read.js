// Inside the AnythingLLM image: its own PDFLoader on every PDF, then the same file with the character maps passed to pdf.js
const fs = require("fs"), path = require("path"), Loader = require(process.argv[2]), dir = "/pdfs", maps = process.argv[3], CJK = /[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/g;
(async () => { for (const mode of maps ? ["as shipped", "with the maps"] : ["as shipped"]) {
  let bad = 0, all = 0; for (const f of fs.readdirSync(dir).filter(f => f.endsWith(".pdf")).sort()) {
    const l = new Loader(path.join(dir, f)); if (mode !== "as shipped") { const get = l.getPdfJS.bind(l); l.getPdfJS = async () => { const p = await get(); return { ...p, getDocument: o => p.getDocument({ ...o, CMapReaderFactory: class { fetch({ name }) { return fs.promises.readFile(path.join(maps, name + ".bcmap")).then(b => ({ cMapData: new Uint8Array(b), compressionType: 1 })); } } }) }; }; }
    const t = (await l.load()).map(d => d.pageContent).join("\n"); if (f !== "control.pdf") { all++; bad += +!(t.match(CJK) || []).length; } process.stdout.write(`${mode} | ${f} | ${JSON.stringify(t)}\n`);
  } process.stdout.write(`${mode}: no Chinese, Japanese or Korean left in ${bad} of ${all}\n`); } process.exit(0); })();
