from io import BytesIO

from fastapi import HTTPException
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PAGES = 200
MAX_EXTRACTED_CHARACTERS = 2_000_000


def extract_chunks(data: bytes) -> list[tuple[int, str]]:
    if not data.startswith(b'%PDF-'):
        raise HTTPException(status_code=400, detail='Please upload a PDF file.')
    try:
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            raise HTTPException(status_code=400, detail='Encrypted PDFs are not supported.')
        if len(reader.pages) > MAX_PAGES:
            raise HTTPException(status_code=400, detail=f'PDFs are limited to {MAX_PAGES} pages.')
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        chunks = []
        total = 0
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ''
            total += len(text)
            if total > MAX_EXTRACTED_CHARACTERS:
                raise HTTPException(status_code=400, detail='The extracted PDF text is too large.')
            chunks.extend((page_number, chunk) for chunk in splitter.split_text(text))
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail='Could not read this PDF.')
    if not chunks:
        raise HTTPException(status_code=400, detail='No text found. Scanned PDFs require OCR, which is not included.')
    return chunks
