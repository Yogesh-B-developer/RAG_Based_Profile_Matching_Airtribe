from pathlib import Path
from pypdf import PdfReader
from docx import Document


class ResumeParser:

    def extract_text(self, file_path: str) -> str:
        """
        Extract text from PDF or DOCX resume.
        """

        path = Path(file_path)

        if path.suffix.lower() == ".pdf":
            return self._read_pdf(path)

        elif path.suffix.lower() == ".docx":
            return self._read_docx(path)

        else:
            raise ValueError(f"Unsupported file type: {path.suffix}")

    def _read_pdf(self, path: Path) -> str:

        reader = PdfReader(path)

        text = ""

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        return text

    def _read_docx(self, path: Path) -> str:

        doc = Document(path)

        text = ""

        for para in doc.paragraphs:
            text += para.text + "\n"

        return text
