"""Runnable CLI example for JobFormAutoFiller."""

from __future__ import annotations

import json
from .agent import FormField, JobFormAutoFiller


def main() -> None:
    profile = {
        "full_name": "Satej Rajeshirke",
        "email": "satejrajeshirke007@gmail.com",
        "phone": "+91 9156994716",
        "linkedin": "https://linkedin.com/in/satej-rajeshirke-2a1a26314",
        "experience_years": 1,
        "skills": ["Python", "FastAPI", "LangChain", "RAG"],
    }
    schema = [
        FormField("candidate_name", "text", required=True),
        FormField("contact_email", "email", required=True),
        FormField("linkedin_profile", "url", required=False),
        FormField("years_of_experience", "number", required=True),
    ]
    agent = JobFormAutoFiller()
    res = agent.fill(profile, schema)
    print("Filled payload:", json.dumps(res.to_payload(), indent=2))
    print("Missing required:", res.missing_required)


if __name__ == "__main__":
    main()
