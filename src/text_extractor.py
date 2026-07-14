import fitz  # PyMuPDF

pdf_path = "dataset/data.pdf"
output_path = "output/extracted.txt"

doc = fitz.open(pdf_path)

with open(output_path, "w", encoding="utf-8") as f:
    for page_num, page in enumerate(doc, start=1):
        f.write(f"\n========== PAGE {page_num} ==========\n\n")
        f.write(page.get_text("text"))
        f.write("\n\n")

doc.close()

print("Extraction completed.")