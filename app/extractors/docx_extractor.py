
from docx import Document
from pathlib import Path


def extract_docx(file_path):
    results = []

    try:
        path = Path(file_path)

        if not path.exists() or path.stat().st_size == 0:
            return results

        document = Document(str(path))

        for index, paragraph in enumerate(document.paragraphs, start=1):
            text = paragraph.text.strip()

            if text:
                results.append({
                    "text": text,
                    "source_file": path.name,
                    "file_type": "docx",
                    "page_number": None,
                    "paragraph_number": index,
                    "timestamp": None
                })

        # Extract text from tables as well.
        for table_index, table in enumerate(document.tables, start=1):
            for row_index, row in enumerate(table.rows, start=1):
                text = " ".join(
                    cell.text.strip() for cell in row.cells
                    if cell.text.strip()
                )

                if text:
                    results.append({
                        "text": text,
                        "source_file": path.name,
                        "file_type": "docx",
                        "page_number": None,
                        "paragraph_number": None,
                        "table_number": table_index,
                        "row_number": row_index,
                        "timestamp": None
                    })

    except Exception as error:
        print(f"[DOCX ERROR] {file_path}: {error}")

    return results
