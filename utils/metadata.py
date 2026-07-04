import re

from datetime import datetime
    

class MetadataExtractor:

    def extract_metadata(self, text: str):

        metadata = {
            "name": self.extract_name(text),
            "skills": self.extract_skills(text),
            "experience_years": self.extract_experience(text),
            "education": self.extract_education(text)
        }

        return metadata

    def extract_name(self, text):

        lines = text.splitlines()

        for line in lines:
            line = line.strip()

            if line:
                return line

        return "Unknown"

    def extract_skills(self, text):

        skill_list = [
            "Python",
            "Java",
            "Spring Boot",
            "Spring",
            "Docker",
            "Kubernetes",
            "AWS",
            "Azure",
            "SQL",
            "MySQL",
            "PostgreSQL",
            "JavaScript",
            "React",
            "Angular",
            "Machine Learning",
            "Deep Learning",
            "TensorFlow",
            "PyTorch",
            "FastAPI",
            "Flask",
            "Git"
        ]

        found = []

        text_lower = text.lower()

        for skill in skill_list:
            if skill.lower() in text_lower:
                found.append(skill)

        return found

    

    def extract_experience(self, text):

        current_date = datetime.now()

        total_months = 0

        pattern = r'([A-Za-z]+)\s+(\d{4})\s*[-–]\s*(Present|[A-Za-z]+\s+\d{4})'

        matches = re.findall(pattern, text)

        month_map = {
            "January":1,
            "February":2,
            "March":3,
            "April":4,
            "May":5,
            "June":6,
            "July":7,
            "August":8,
            "September":9,
            "October":10,
            "November":11,
            "December":12
        }

        for start_month, start_year, end in matches:

            start = datetime(
                int(start_year),
                month_map[start_month],
                1
            )

            if end == "Present":

                finish = current_date

            else:

                end_month, end_year = end.split()

                finish = datetime(
                    int(end_year),
                    month_map[end_month],
                    1
                )

            months = (
                (finish.year - start.year) * 12
                +
                finish.month
                -
                start.month
            )
        
            total_months += months

        return round(total_months / 12, 1)

    def extract_education(self, text):

        education_keywords = [
            "B.Tech",
            "BE",
            "B.E",
            "M.Tech",
            "ME",
            "M.E",
            "Bachelor",
            "Master",
            "MBA",
            "BCA",
            "MCA"
        ]

        for degree in education_keywords:
            if degree.lower() in text.lower():
                return degree

        return "Unknown"
