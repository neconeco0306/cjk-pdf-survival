// Copied into the Cherry Studio checkout: two of its PDF text functions on every PDF in PDFS, with the maps where the app looks for them
import { readdirSync, readFileSync } from 'node:fs'
import path from 'node:path'

import { application } from '@application'
import { expect, it, vi } from 'vitest'

import { extractPdfText } from '../pdf'
import { extractPdfTextLayerMarkdown } from '../pdfText'

const dir = process.env.PDFS!
it.each(readdirSync(dir).filter((f) => f.endsWith('.pdf')))('%s', async (file) => {
  vi.spyOn(application, 'getPath').mockImplementation(() => path.resolve('node_modules', 'pdfjs-dist', 'cmaps'))
  const want = JSON.parse(readFileSync(path.join(dir, 'expected.json'), 'utf8'))[file.slice(0, -4)]?.text ?? '請求書 合計金額 株式会社'
  const flat = (s: string) => s.replace(/\s/g, '')
  const data = () => new Uint8Array(readFileSync(path.join(dir, file)))
  expect(flat(await extractPdfText(data()))).toContain(flat(want))
  expect(flat(await extractPdfTextLayerMarkdown(data()))).toContain(flat(want))
})
