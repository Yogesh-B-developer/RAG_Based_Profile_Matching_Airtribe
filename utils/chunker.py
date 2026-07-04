import re
from langchain_text_splitters import RecursiveCharacterTextSplitter


class ResumeChunker:

    def __init__(self):

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=600,
            chunk_overlap=100,
            separators=[
                "\n\n",
                "\n",
                ". ",
                " ",
                ""
            ]
        )

    def chunk_resume(self, text: str):

        section_headers = [
            "summary",
            "profile",
            "experience",
            "work experience",
            "professional experience",
            "skills",
            "technical skills",
            "projects",
            "education",
            "certifications",
            "achievements"
        ]

        pattern = r"(?i)^(" + "|".join(re.escape(h) for h in section_headers) + r")\s*$"

        lines = text.splitlines()

        chunks = []

        current_section = "General"
        current_content = []

        for line in lines:

            line = line.strip()

            if not line:
                continue

            if re.match(pattern, line):

                if current_content:
                    chunks.extend(
                        self._split_section(
                            current_section,
                            "\n".join(current_content)
                        )
                    )

                current_section = line
                current_content = []

            else:

                current_content.append(line)

        if current_content:

            chunks.extend(
                self._split_section(
                    current_section,
                    "\n".join(current_content)
                )
            )

        return chunks

    def _split_section(self, section, content):

        split_chunks = self.text_splitter.split_text(content)

        return [
            {
                "section": section,
                "content": chunk
            }
            for chunk in split_chunks
        ]
