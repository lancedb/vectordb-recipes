import unittest

from compare import example, report
from score import calculate

SAMPLE = {"ranks": [[0, 1], [0, 1], [1, 2], [1, 1], [1, 1], [1, 1]]}


class Search(unittest.TestCase):
    def test_lancedb_ranks(self):
        self.assertEqual(example(), SAMPLE)


class Scores(unittest.TestCase):
    def test_two_improvements_and_one_regression(self):
        result = report(SAMPLE)
        self.assertEqual(
            result["changed_ranks"],
            [
                {"query": 1, "l2": 0, "cosine": 1},
                {"query": 2, "l2": 0, "cosine": 1},
                {"query": 3, "l2": 1, "cosine": 2},
            ],
        )
        self.assertEqual(result["improved"], 2)
        self.assertEqual(result["regressed"], 1)
        self.assertEqual(result["l2_mrr"], 0.6667)
        self.assertEqual(result["cosine_mrr"], 0.9167)
        self.assertEqual(result["change"], 0.25)
        lower, upper = result["interval_95"]
        self.assertLess(lower, 0)
        self.assertGreater(upper, 0)

    def test_resampling_keeps_the_two_ranks_paired(self):
        result = calculate({"ranks": [[1, 1], [2, 2], [3, 3], [0, 0]]})
        self.assertEqual(result["interval_95"], [0, 0])
        self.assertEqual(result["l2_mrr"], 0.4583)

    def test_rejects_bad_pairs(self):
        for ranks in ([], [[1]], [[-1, 2]], [[3, 4]], [[True, 1]]):
            with self.assertRaises(ValueError):
                calculate({"ranks": ranks})


if __name__ == "__main__":
    unittest.main()
