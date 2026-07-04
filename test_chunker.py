from utils.parser import ResumeParser
from utils.chunker import ResumeChunker

parser = ResumeParser()
chunker = ResumeChunker()

text = parser.extract_text("resumes/yogesh_Resume_dev.pdf")   # Replace with your filename

chunks = chunker.chunk_resume(text)

for chunk in chunks:
    print("=" * 50)
    print("SECTION:", chunk["section"])
    print(chunk["content"])
