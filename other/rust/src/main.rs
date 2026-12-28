fn main() -> Result<(), Box<dyn std::error::Error>> {
    let a: Vec<String> = std::env::args().collect();
    let text = if a[1] == "lopdf" {
        let d = lopdf::Document::load(&a[2])?;
        let pages: Vec<u32> = d.get_pages().keys().copied().collect();
        d.extract_text(&pages)?
    } else {
        pdf_extract::extract_text(&a[2])?
    };
    print!("{text}");
    Ok(())
}
