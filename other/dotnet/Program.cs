using UglyToad.PdfPig;
using UglyToad.PdfPig.DocumentLayoutAnalysis.TextExtractor;

using var o = new StreamWriter(Console.OpenStandardOutput(), new System.Text.UTF8Encoding(false));
using var d = PdfDocument.Open(args[0]);
foreach (var p in d.GetPages()) o.WriteLine(ContentOrderTextExtractor.GetText(p));
