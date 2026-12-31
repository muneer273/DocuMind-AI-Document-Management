from io import BytesIO
from pathlib import Path
import zipfile
from pypdf import PdfReader
from docx import Document

MAX_BYTES=8*1024*1024
MAX_TEXT=180000
def extract(filename,data):
    if not data or len(data)>MAX_BYTES:raise ValueError('File must be between 1 byte and 8 MB.')
    ext=Path(filename).suffix.lower()
    if ext=='.pdf':
        try:
            reader=PdfReader(BytesIO(data))
            if reader.is_encrypted:raise ValueError('Encrypted PDFs are not supported.')
            if len(reader.pages)>100:raise ValueError('PDF limit is 100 pages.')
            parts=[(f'Page {i+1}',p.extract_text() or '') for i,p in enumerate(reader.pages)]
        except ValueError:raise
        except Exception:raise ValueError('Could not read PDF.')
    elif ext=='.docx':
        try:
            with zipfile.ZipFile(BytesIO(data)) as z:
                if len(z.infolist())>1000 or sum(x.file_size for x in z.infolist())>40*1024*1024:raise ValueError('DOCX exceeds decompression limit.')
            doc=Document(BytesIO(data)); parts=[]
            for i,p in enumerate(doc.paragraphs):
                if p.text.strip():parts.append((f'Paragraph {i+1}',p.text))
            for i,table in enumerate(doc.tables):
                text='\n'.join(' | '.join(c.text for c in row.cells) for row in table.rows)
                if text.strip():parts.append((f'Table {i+1}',text))
        except ValueError:raise
        except Exception:raise ValueError('Could not read DOCX.')
    elif ext in ('.txt','.md'):
        try:text=data.decode('utf-8-sig')
        except UnicodeDecodeError:raise ValueError('Text files must use UTF-8.')
        parts=[(f'Section {i+1}',p.strip()) for i,p in enumerate(text.split('\n\n')) if p.strip()]
    else:raise ValueError('Use PDF, DOCX, TXT or Markdown.')
    if sum(len(s) for _,s in parts)>MAX_TEXT:raise ValueError('Extracted document exceeds 180,000 characters.')
    if not any(s.strip() for _,s in parts):raise ValueError('No readable text found. Scanned PDFs require OCR, which is not included.')
    return ext[1:].upper(),parts
