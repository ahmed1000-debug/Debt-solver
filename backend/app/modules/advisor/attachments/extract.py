"""Pull text (or page images, for scans and photos) out of an uploaded file."""
import io
from dataclasses import dataclass, field

import pymupdf
from docx import Document
from openpyxl import load_workbook
from PIL import Image

from app.core.errors import AppError

MAX_SCAN_PAGES = 4        # image-only PDF pages sent to the vision model
MAX_SHEET_ROWS = 200
MAX_SHEET_COLUMNS = 30
MIN_CHARS_PER_PAGE = 40   # below this a PDF page counts as a scan
IMAGE_MAX_SIDE = 1600
IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
KINDS = {"pdf": "pdf", "docx": "word", "xlsx": "excel", "csv": "text", "txt": "text",
         **{ext: "image" for ext in IMAGE_EXTENSIONS}}


@dataclass
class Extracted:
    kind: str
    text: str = ""
    images: list[bytes] = field(default_factory=list)  # JPEG/PNG pages to transcribe


def kind_of(filename: str) -> str:
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in KINDS:
        raise AppError(415, "unsupported_file",
                       "Upload a PDF, Word, Excel, CSV, text or image (PNG, JPG, WebP) file")
    return KINDS[extension]


def _pdf(data: bytes) -> Extracted:
    try:
        document = pymupdf.open(stream=data, filetype="pdf")
    except Exception as error:
        raise AppError(422, "unreadable_file", "This PDF could not be opened") from error
    pages = [page.get_text().strip() for page in document]
    if sum(len(p) for p in pages) >= MIN_CHARS_PER_PAGE * max(1, len(pages)):
        return Extracted("pdf", "\n\n".join(f"[Page {i + 1}]\n{p}" for i, p in enumerate(pages) if p))
    images = [document[i].get_pixmap(matrix=pymupdf.Matrix(1.6, 1.6)).tobytes("png")
              for i in range(min(len(document), MAX_SCAN_PAGES))]
    return Extracted("pdf", images=images)  # a scan: the vision model reads the pages


def _docx(data: bytes) -> Extracted:
    try:
        document = Document(io.BytesIO(data))
    except Exception as error:
        raise AppError(422, "unreadable_file", "This Word file could not be opened") from error
    lines = [p.text for p in document.paragraphs if p.text.strip()]
    for table in document.tables:
        lines += [" | ".join(cell.text.strip() for cell in row.cells) for row in table.rows]
    return Extracted("word", "\n".join(lines))


def _xlsx(data: bytes) -> Extracted:
    try:
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception as error:
        raise AppError(422, "unreadable_file", "This Excel file could not be opened") from error
    parts = []
    for sheet in book.worksheets:
        rows = []
        for row in sheet.iter_rows(max_row=MAX_SHEET_ROWS, max_col=MAX_SHEET_COLUMNS, values_only=True):
            if any(cell is not None for cell in row):
                rows.append(" | ".join("" if cell is None else str(cell) for cell in row))
        if rows:
            parts.append(f"[Sheet: {sheet.title}]\n" + "\n".join(rows))
    return Extracted("excel", "\n\n".join(parts))


def _text(data: bytes) -> Extracted:
    return Extracted("text", data.decode("utf-8-sig", errors="replace"))


def _image(data: bytes) -> Extracted:
    try:
        picture = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception as error:
        raise AppError(422, "unreadable_file", "This image could not be opened") from error
    picture.thumbnail((IMAGE_MAX_SIDE, IMAGE_MAX_SIDE))
    out = io.BytesIO()
    picture.save(out, format="JPEG", quality=85)
    return Extracted("image", images=[out.getvalue()])


_READERS = {"pdf": _pdf, "word": _docx, "excel": _xlsx, "text": _text, "image": _image}


def extract(filename: str, data: bytes) -> Extracted:
    return _READERS[kind_of(filename)](data)
