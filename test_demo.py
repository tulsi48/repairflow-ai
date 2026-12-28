import unittest
from demo import batch, cases, run, ROWS
from agent import answer


class Tests(unittest.TestCase):
    def test_cases(self):
        rows = batch()
        for i, (s, reason) in enumerate(
            zip(
                cases(rows),
                [
                    "Invalid",
                    "No answer",
                    "contradicts",
                    "Clarify",
                    "full",
                    "Urgent",
                    "FAQ",
                    "Suppress",
                ],
            ),
            1,
        ):
            with self.subTest(case=i):
                self.assertEqual(s["action"], "stop" if i == 8 else "human")
                self.assertIn(reason, s["reason"])
        booked = [(s["tech"], s["slot"]) for s in rows if s["action"] == "book"]
        self.assertEqual(len(set(booked)), len(booked))
        self.assertEqual(len(booked), 7)
        self.assertEqual(rows[1]["details"]["landmark"], "मंदिर")
        self.assertEqual(rows[9]["action"], "cancel")
        self.assertEqual(rows[11]["slot"], "14")
        self.assertIn("299", rows[0]["chat"][-1])
        self.assertFalse(answer("total repair cost?")[0])

    def test_failure(self):
        with self.assertRaises(RuntimeError):
            run(1, ROWS[0], [], fail=True)
