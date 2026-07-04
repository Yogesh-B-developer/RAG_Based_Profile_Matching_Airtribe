from pathlib import Path

from utils.parser import ResumeParser
from utils.metadata import MetadataExtractor

parser = ResumeParser()
extractor = MetadataExtractor()

resume_path = next(Path("resumes").glob("*.pdf"))

text = parser.extract_text(str(resume_path))

metadata = extractor.extract_metadata(text)

print(metadata)
