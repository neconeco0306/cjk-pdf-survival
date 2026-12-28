package main

import (
	"io"
	"log"
	"os"

	"github.com/ledongthuc/pdf"
)

func main() {
	f, r, err := pdf.Open(os.Args[1])
	if err != nil {
		log.Fatal(err)
	}
	defer f.Close()
	t, err := r.GetPlainText()
	if err != nil {
		log.Fatal(err)
	}
	if _, err := io.Copy(os.Stdout, t); err != nil {
		log.Fatal(err)
	}
}
