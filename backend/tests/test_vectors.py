import unittest

from app.services.vectors import cosine_similarity


class CosineSimilarityTests(unittest.TestCase):
    def test_identical_and_orthogonal_vectors(self):
        self.assertAlmostEqual(cosine_similarity([1.0, 2.0], [1.0, 2.0]), 1.0)
        self.assertAlmostEqual(cosine_similarity([1.0, 0.0], [0.0, 1.0]), 0.0)

    def test_zero_vector(self):
        self.assertEqual(cosine_similarity([0.0, 0.0], [1.0, 2.0]), 0.0)

    def test_mismatched_dimensions(self):
        with self.assertRaises(ValueError):
            cosine_similarity([1.0], [1.0, 2.0])


if __name__ == '__main__':
    unittest.main()
