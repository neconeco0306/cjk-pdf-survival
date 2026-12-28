<?php
ini_set("display_errors", "stderr");
require __DIR__ . "/vendor/autoload.php";
echo (new \Smalot\PdfParser\Parser())->parseFile($argv[1])->getText();
