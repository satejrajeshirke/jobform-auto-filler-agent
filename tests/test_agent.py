import unittest

from jobform_agent import FormField, JobFormAutoFiller


class TestJobFormAutoFiller(unittest.TestCase):
    def test_maps_synonyms_and_validates(self):
        profile = {
            "full_name": "Satej",
            "email": "satej@example.com",
            "linkedin": "https://linkedin.com/in/satej",
            "experience_years": 2,
        }
        schema = [
            FormField("applicant_name", "text", required=True),
            FormField("contact_email", "email", required=True),
            FormField("linkedin_url", "url", required=False),
            FormField("yoe", "number", required=True),
        ]
        res = JobFormAutoFiller().fill(profile, schema)
        self.assertEqual(res.missing_required, [])
        payload = res.to_payload()
        self.assertEqual(payload["applicant_name"], "Satej")
        self.assertEqual(payload["contact_email"], "satej@example.com")

    def test_invalid_email_and_missing_required(self):
        profile = {"email": "not-an-email"}
        schema = [
            FormField("email", "email", required=True),
            FormField("full_name", "text", required=True),
        ]
        res = JobFormAutoFiller().fill(profile, schema)
        self.assertIn("email", res.missing_required)
        self.assertIn("full_name", res.missing_required)


if __name__ == "__main__":
    unittest.main()
