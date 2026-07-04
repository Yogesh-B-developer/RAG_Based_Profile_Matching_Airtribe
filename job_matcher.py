from pathlib import Path

import time

import chromadb
from langchain_huggingface import HuggingFaceEmbeddings


class JobMatcher:

    def generate_reasoning(self, matched, missing):

        reasons = []

        if matched:
            reasons.append(
                "Matched skills: " + ", ".join(matched)
            )

        if missing:
            reasons.append(
                "Missing skills: " + ", ".join(missing)
            )

        return ". ".join(reasons)

    def build_json_response(
        self,
        job_description,
        grouped_candidates,
        jd_skills
):

        response = {

            "job_description": job_description,

            "top_matches": []

        }

        for candidate, data in grouped_candidates.items():

            keyword_result = self.keyword_match(
                jd_skills,
                data["skills"]
            )

            score = self.calculate_match_score(
                data["distances"],
                keyword_result["score"]
            )

            reasoning = self.generate_reasoning(
                keyword_result["matched"],
                keyword_result["missing"]
            )

            response["top_matches"].append({

                "candidate_name": candidate,

                "resume_path": data["resume_path"],

                "match_score": score["final_score"],

                "matched_skills": keyword_result["matched"],

                "relevant_excerpts": data["documents"][:2],

                "reasoning": reasoning

            })

        response["top_matches"].sort(
            key=lambda x: x["match_score"],
            reverse=True
        )

        return response

    def match_job(self, jd_path):

        job_description = self.load_job_description(jd_path)

        jd_skills = self.extract_keywords(job_description)

        results = self.semantic_search(job_description)

        grouped = self.group_by_candidate(results)

        return self.build_json_response(
            job_description,
            grouped,
            jd_skills
        )

    def calculate_match_score(self, distances, keyword_score):

        # Best semantic match (lowest distance)
        best_distance = min(distances)

        # Convert distance into percentage
        semantic_score = max(
            0,
            min(100, int((2 - best_distance) / 2 * 100))
        )

        keyword_percentage = int(keyword_score * 100)

        final_score = int(
            semantic_score * 0.7 +
            keyword_percentage * 0.3
        )

        return {
            "semantic_score": semantic_score,
            "keyword_score": keyword_percentage,
            "final_score": final_score
        }

    def keyword_match(self, jd_skills, resume_skills):
        matched = []
        missing = []

        resume_skill_set = {skill.lower() for skill in resume_skills}

        for skill in jd_skills:

            if skill.lower() in resume_skill_set:
                matched.append(skill)
            else:
                missing.append(skill)

        return {
            "matched": matched,
            "missing": missing,
            "score": len(matched) / len(jd_skills) if jd_skills else 0
        }
    
    import re

    def extract_keywords(self, job_description):

        common_skills = [
            "Python",
            "Java",
            "Spring Boot",
            "Spring",
            "FastAPI",
            "Flask",
            "React",
            "Angular",
            "Docker",
            "Kubernetes",
            "AWS",
            "Azure",
            "SQL",
            "MySQL",
            "PostgreSQL",
            "Git",
            "Machine Learning",
            "Deep Learning",
            "TensorFlow",
            "PyTorch"
        ]

        found = []

        jd_lower = job_description.lower()

        for skill in common_skills:

            if skill.lower() in jd_lower:
                found.append(skill)

        return found

    def group_by_candidate(self, results):

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        grouped = {}

        for doc, metadata, distance in zip(documents, metadatas, distances):

            candidate = metadata["candidate_name"]

            if candidate not in grouped:

                grouped[candidate] = {

                    "candidate_name": candidate,
                    "resume_path": metadata["resume_path"],
                    "skills": metadata["skills"].split(", "),
                    "sections": [],
                    "documents": [],
                    "distances": []
                }

            grouped[candidate]["sections"].append(metadata["section"])
            grouped[candidate]["documents"].append(doc)
            grouped[candidate]["distances"].append(distance)

        return grouped

    def __init__(self):

        self.embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        self.client = chromadb.PersistentClient(path="chroma_db")

        self.collection = self.client.get_collection("resumes")

    def load_job_description(self, path):

        with open(path, "r", encoding="utf-8") as file:
            return file.read()

    def semantic_search(self, job_description, top_k=10):

        embedding = self.embedding_model.embed_query(job_description)

        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k
        )

        return results
    
    def format_results(self, results):

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        formatted_results = []

        for doc, metadata, distance in zip(documents, metadatas, distances):

            # Convert distance to similarity score
            match_score = max(0, min(100, int((2 - distance) / 2 * 100)))

            formatted_results.append({
                "candidate_name": metadata["candidate_name"],
                "resume_path": metadata["resume_path"],
                "section": metadata["section"],
                "match_score": match_score,
                "matched_skills": metadata["skills"].split(", "),
                "relevant_excerpt": doc[:250] + "..." if len(doc) > 250 else doc,
                "reasoning": f"Matched based on {metadata['section']} section."
            })

        return

if __name__ == "__main__":

    import json

    matcher = JobMatcher()

    start = time.time()

    result = matcher.match_job(
        "jobs/python_backend.txt"
    )

    end = time.time()

    print(json.dumps(result, indent=4))

    print()

    print(f"Search Latency : {(end-start)*1000:.2f} ms")
