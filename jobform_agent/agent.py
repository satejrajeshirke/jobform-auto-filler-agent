"""Maps user profile/resume data to arbitrary form schemas with validation & confidence."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any, Dict, List, Optional, Sequence


FIELD_SYNONYMS: Dict[str, Sequence[str]] = {
    "full_name": ("name", "full_name", "applicant_name", "candidate_name"),
    "email": ("email", "email_address", "e_mail", "contact_email"),
    "phone": ("phone", "phone_number", "mobile", "telephone", "contact_number"),
    "linkedin": ("linkedin", "linkedin_url", "linkedin_profile"),
    "github": ("github", "github_url", "github_profile"),
    "location": ("location", "city", "address", "current_location"),
    "experience_years": ("experience", "years_of_experience", "experience_years", "yoe"),
    "skills": ("skills", "technical_skills", "key_skills"),
}


@dataclass
class FormField:
    name: str
    field_type: str = "text"  # text, email, phone, number, url, list
    required: bool = False


@dataclass
class FieldMatch:
    field_name: str
    value: Any
    confidence: float
    valid: bool
    error: Optional[str] = None


@dataclass
class FormFillResult:
    matches: List[FieldMatch] = field(default_factory=list)
    missing_required: List[str] = field(default_factory=list)

    def to_payload(self) -> Dict[str, Any]:
        return {m.field_name: m.value for m in self.matches if m.valid and m.value is not None}


class JobFormAutoFiller:
    """Maps a candidate profile dict to a target form schema."""

    def __init__(self, min_confidence: float = 0.5) -> None:
        self.min_confidence = min_confidence

    @staticmethod
    def _normalize(name: str) -> str:
        return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")

    def _resolve_profile_key(self, field_name: str, profile: Dict[str, Any]) -> tuple[Optional[str], float]:
        norm = self._normalize(field_name)
        norm_profile = {self._normalize(k): k for k in profile.keys()}

        if norm in norm_profile:
            return norm_profile[norm], 1.0

        for canonical, aliases in FIELD_SYNONYMS.items():
            if norm in aliases or any(a in norm for a in aliases):
                if canonical in norm_profile:
                    return norm_profile[canonical], 0.9
                for a in aliases:
                    if a in norm_profile:
                        return norm_profile[a], 0.85

        return None, 0.0

    @staticmethod
    def _validate(value: Any, field_type: str) -> tuple[bool, Optional[str]]:
        if value is None or value == "":
            return False, "empty_value"
        if field_type == "email":
            ok = bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", str(value)))
            return (True, None) if ok else (False, "invalid_email")
        if field_type == "url":
            ok = str(value).startswith(("http://", "https://"))
            return (True, None) if ok else (False, "invalid_url")
        if field_type == "number":
            try:
                float(value)
                return True, None
            except (TypeError, ValueError):
                return False, "invalid_number"
        return True, None

    def fill(self, profile: Dict[str, Any], schema: Sequence[FormField]) -> FormFillResult:
        result = FormFillResult()
        for f in schema:
            key, conf = self._resolve_profile_key(f.name, profile)
            if key is None or conf < self.min_confidence:
                if f.required:
                    result.missing_required.append(f.name)
                result.matches.append(
                    FieldMatch(field_name=f.name, value=None, confidence=conf, valid=False, error="unmapped")
                )
                continue

            val = profile[key]
            valid, err = self._validate(val, f.field_type)
            if not valid and f.required:
                result.missing_required.append(f.name)
            result.matches.append(
                FieldMatch(field_name=f.name, value=val, confidence=conf, valid=valid, error=err)
            )
        return result
