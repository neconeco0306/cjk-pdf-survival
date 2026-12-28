require "pdf-reader"
$stdout.set_encoding("UTF-8")
PDF::Reader.new(ARGV[0]).pages.each { |p| puts p.text }
