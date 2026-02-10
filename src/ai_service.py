import os
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class AIResumeScorer:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        self.client = OpenAI(api_key=api_key)

    def score_resume(
        self, resume_text: str, job_description: str, required_skills: str
    ) -> tuple[int, str]:
        try:
            logger.info("Starting AI resume scoring")

            prompt = self._build_prompt(resume_text, job_description, required_skills)

            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert HR recruiter who scores resumes objectively.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=500,
                timeout=30.0,
            )

            content = response.choices[0].message.content
            score, feedback = self._parse_response(content)

            logger.info(f"AI scoring completed: score={score}")
            return score, feedback

        except Exception as error:
            logger.error(f"AI scoring failed: {str(error)}")
            return 50, f"AI scoring unavailable. Manual review required. Error: {str(error)}"

    def _build_prompt(
        self, resume_text: str, job_description: str, required_skills: str
    ) -> str:
        return f"""Score this resume against the job requirements on a scale of 0-100.

Job Description:
{job_description}

Required Skills:
{required_skills}

Resume:
{resume_text}

Provide your response in this exact format:
SCORE: [number 0-100]
FEEDBACK: [2-3 sentences explaining the score, highlighting strengths and gaps]
"""

    def _parse_response(self, content: str) -> tuple[int, str]:
        lines = content.strip().split("\n")
        score = 50
        feedback = "Unable to parse AI response"
        feedback_lines = []
        collecting_feedback = False

        for line in lines:
            if line.startswith("SCORE:"):
                try:
                    score = int(line.replace("SCORE:", "").strip())
                    score = max(0, min(100, score))
                except ValueError:
                    pass
            elif line.startswith("FEEDBACK:"):
                collecting_feedback = True
                feedback_lines.append(line.replace("FEEDBACK:", "").strip())
            elif collecting_feedback and line.strip():
                feedback_lines.append(line.strip())

        if feedback_lines:
            feedback = " ".join(feedback_lines)

        return score, feedback
