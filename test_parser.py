from utils.parser import ResumeParser

parser = ResumeParser()

text = parser.extract_text("resumes/yogesh_Resume_dev.pdf")

print(text)
