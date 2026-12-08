from django.test import SimpleTestCase

from .arena_cases import ARENA_CASES, FRAUDSTER_REPLIES, INNOCENT_REPLIES
from .arena_content import case_evidence, cross_examine_reply, pick_case


class ArenaCasesTests(SimpleTestCase):
    def test_cases_are_complete_in_every_language(self):
        self.assertGreaterEqual(len(ARENA_CASES), 10)
        self.assertEqual(len({c["code"] for c in ARENA_CASES}), len(ARENA_CASES))
        for case in ARENA_CASES:
            for lang in ("uz", "ru", "en"):
                self.assertTrue(case["title"][lang], case["code"])
                self.assertTrue(case["incident"][lang], case["code"])
                self.assertIn("Aziz", case_evidence(case, lang, "Aziz"), case["code"])
                for alibi in case["innocent_alibis"] + case["fraudster_alibis"]:
                    self.assertTrue(alibi[lang], case["code"])
                    self.assertNotIn("(", alibi[lang][:1])

    def test_recent_cases_are_skipped(self):
        recent = tuple(c["code"] for c in ARENA_CASES[:-1])
        for _ in range(20):
            self.assertEqual(pick_case(exclude=recent)["code"], ARENA_CASES[-1]["code"])

    def test_replies_do_not_repeat_until_the_pool_runs_out(self):
        used = set()
        for _ in range(len(INNOCENT_REPLIES)):
            line = cross_examine_reply(target_name="A", is_fraudster=False, other_name="B", lang="en", used=used)
            self.assertNotIn(line, used)
            used.add(line)
        self.assertEqual(len(FRAUDSTER_REPLIES), len({e["en"] for e in FRAUDSTER_REPLIES}))
