from pathlib import Path
import chromadb

import time

from langchain_huggingface import HuggingFaceEmbeddings

from utils.parser import ResumeParser
from utils.chunker import ResumeChunker
from utils.metadata import MetadataExtractor


class ResumeRAG:

    def __init__(self):

        self.parser = ResumeParser()
        self.chunker = ResumeChunker()
        self.metadata = MetadataExtractor()

        self.embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.client = chromadb.PersistentClient(path="chroma_db")

        self.collection = self.client.get_or_create_collection(
            name="resumes"
        )

    def index_resumes(self):

        resume_folder = Path("resumes")

        for resume_file in resume_folder.glob("*"):

            print(f"Processing {resume_file.name}")

            text = self.parser.extract_text(str(resume_file))

            metadata = self.metadata.extract_metadata(text)

            chunks = self.chunker.chunk_resume(text)

            for index, chunk in enumerate(chunks):

                embedding = self.embedding_model.embed_query(
                    chunk["content"]
                )

                self.collection.add(
                    ids=[f"{resume_file.stem}_{index}"],

                    embeddings=[embedding],

                    documents=[chunk["content"]],

                    metadatas=[
                        {
                            "candidate_name": metadata["name"],
                            "section": chunk["section"],
                            "skills": ", ".join(metadata["skills"]),
                            "experience": metadata["experience_years"],
                            "education": metadata["education"],
                            "resume_path": str(resume_file)
                        }
                    ]
                )

        print("All resumes indexed successfully!")


if __name__ == "__main__":

    start = time.time()

    rag = ResumeRAG()

    rag.index_resumes()

    end = time.time()

    print(f"\nIndexing Time: {end-start:.2f} seconds")
