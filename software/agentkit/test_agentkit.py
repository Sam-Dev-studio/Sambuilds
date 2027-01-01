import unittest
from pathlib import Path

import agentkit


class AgentkitTests(unittest.TestCase):
    def test_load_skills(self):
        skills = agentkit.load_skills()
        self.assertGreaterEqual(len(skills), 1)
        names = {s["name"] for s in skills}
        self.assertIn("grill-me", names)

    def test_find_skill(self):
        skill = agentkit.find_skill("grill-me")
        self.assertIsNotNone(skill)
        self.assertIn("Ask", skill["body"])

    def test_prompt_builds(self):
        code = agentkit.main(["prompt", "grill-me", "Add a login form"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
