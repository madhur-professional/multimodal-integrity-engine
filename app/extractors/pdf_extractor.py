
import fitz
from pathlib import Path


def extract_pdf(file_path):
    results = []

    try:
        path = Path(file_path)

        # skip empty or missing files without crashing
        if not path.exists() or path.stat().st_size == 0:
            return results

        with fitz.open(str(path)) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text("text").strip()

                # keep page number for citation in final report
                if text:
                    results.append({
                        "text": text,
                        "source_file": path.name,
                        "file_type": "pdf",
                        "page_number": page_number,
                        "timestamp": None
                    })

    except Exception as error:
        print(f"[PDF ERROR] {file_path}: {error}")

    return results

