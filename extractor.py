import pdfplumber
import os

os.makedirs("data", exist_ok=True)

def extract_from_pdf(path):
    text_parts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")
    return "\n\n".join(text_parts)

if __name__ == "__main__":
    pdf_path = "/Users/sabiachowdhury/Downloads/Skin Care Routine.pdf" 
    blob = extract_from_pdf(pdf_path)
    with open("data/raw_blob.txt", "w", encoding="utf-8") as f:
        f.write(blob)
    print("Saved data/raw_blob.txt, length:", len(blob))
