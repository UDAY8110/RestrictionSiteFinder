import unittest
from restriction_utils import clean_sequence, find_sites, EXAMPLE


class SiteTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(clean_sequence(" gaa\nttc\t"), "GAATTC")

    def test_bad_input(self):
        for value in ["", " \n", "ATGN", "AUGC", ">dna\nATGC"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                find_sites(value, ["EcoRI"])

    def test_example(self):
        rows = find_sites(EXAMPLE, ["EcoRI", "BamHI", "HindIII"])
        self.assertEqual(len(EXAMPLE), 25)
        self.assertEqual([row["Start (1-based)"] for row in rows], [4, 12, 20])
        self.assertEqual([row["End (inclusive)"] for row in rows], [9, 17, 25])
        self.assertEqual([row["Top-strand cut after base"] for row in rows], [4, 12, 20])

    def test_boundary(self):
        self.assertEqual(find_sites("GAATTC", ["EcoRI"])[0]["Start (1-based)"], 1)
        self.assertEqual(find_sites("TTGAATTC", ["EcoRI"])[0]["End (inclusive)"], 8)

    def test_multiple(self):
        rows = find_sites("GAATTCGAATTC", ["EcoRI"])
        self.assertEqual([row["Start (1-based)"] for row in rows], [1, 7])

    def test_no_match(self):
        for value in ["A", "ATGC", "AAAAAA"]:
            self.assertEqual(find_sites(value, ["EcoRI"]), [])

    def test_selection(self):
        self.assertEqual(len(find_sites(EXAMPLE, ["HindIII"])), 1)
        self.assertEqual(find_sites(EXAMPLE, []), [])

    def test_unknown_enzyme(self):
        with self.assertRaises(ValueError):
            find_sites(EXAMPLE, ["Unknown"])


if __name__ == "__main__":
    unittest.main()
