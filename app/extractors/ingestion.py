
from pathlib import Path

from app.extractors.pdf_extractor import extract_pdf
from app.extractors.docx_extractor import extract_docx
from app.extractors.video_extractor import extract_video


def extract_file(file_path):
    path = Path(file_path)

    if not path.exists():
        print(f"[WARNING] File not found: {path}")
        return []

    extension = path.suffix.lower()

    extractors = {
        ".pdf": extract_pdf,
        ".docx": extract_docx,
        ".mp4": extract_video
    }

    extractor = extractors.get(extension)

    if extractor is None:
        print(f"[WARNING] Unsupported file type: {extension}")
        return []

    print(f"[PROCESSING] {path.name}")

    results = extractor(path)

    print(f"[COMPLETED] {path.name}: {len(results)} records")

    return results


def extract_directory(directory):
    directory = Path(directory)
    all_results = []

    if not directory.exists():
        print(f"[ERROR] Directory not found: {directory}")
        return all_results

    supported_extensions = {".pdf", ".docx", ".mp4"}

    for file_path in sorted(directory.iterdir()):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            try:
                records = extract_file(file_path)
                all_results.extend(records)
            except Exception as error:
                print(f"[ERROR] Skipping {file_path.name}: {error}")

    return all_results
