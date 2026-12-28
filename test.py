import unittest, score, make_pdfs, json, os
class T(unittest.TestCase):
    def test_judge(self):
        w = "請求書 合計金額"
        for got, code, want in (("請求書 合計金額\nTotal 12,800", 0, "ok"), ("請 求 書合計 金額 Total 12,800", 0, "ok"), ("Total 12,800", 0, "lost"), ("", 0, "lost"), ("Total 12,800\n\n-- 1 of 1 --", 0, "lost"),
                                ("ê‘ãÅèëçáåv Total 12,800", 0, "garbled"), ("\ufffd"*7, 0, "garbled"), ("請求書 合計金額", 1, "error")):
            self.assertEqual(score.judge(w, got, code)[0], want, got)
    def test_committed_pdfs_match_the_generator(self):
        for n, c in make_pdfs.CASES.items():
            with open(os.path.join(score.H, "pdfs", n + ".pdf"), "rb") as f: self.assertEqual(f.read(), make_pdfs.build(*c), n)
    def test_no_home_folder_in_results(self):
        for n in os.listdir(score.H):
          if n.startswith("results"):
            with open(os.path.join(score.H, n), encoding="utf-8") as f: self.assertNotRegex(f.read(), r"/(Users|home)/(?!runner/)")
unittest.main()
