import csv
from fractions import Fraction
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import flips


class MatchedCases(unittest.TestCase):
    def test_original_example(self):
        c = flips.compare(Path(__file__).with_name('example.csv'))
        self.assertEqual((sum(c.values()), c['0', '1'], c['1', '0']), (8, 4, 1))
        self.assertEqual(flips.exact(4, 1), Fraction(3, 8))

    def test_grouped_matches_enumeration(self):
        for counts in product(range(-2, 3), repeat=4):
            tail = sum(abs(sum(x * s for x, s in zip(counts, signs))) >= abs(sum(counts))
                       for signs in product((-1, 1), repeat=4))
            self.assertEqual(flips.grouped_exact(counts), Fraction(tail, 16), counts)

    def test_singletons_recover_mcnemar(self):
        for g, l in product(range(10), repeat=2):
            changes = [1] * g + [-1] * l + [0]
            self.assertEqual(flips.grouped_exact(changes), flips.exact(g, l))

    def test_repeats_and_cancellation(self):
        self.assertEqual(flips.grouped_exact([4, 4, 0]), Fraction(1, 2))
        self.assertEqual(flips.exact(8, 0), Fraction(1, 128))
        self.assertEqual(flips.grouped_exact([0, 2, -2]), 1)
        self.assertEqual(flips.grouped_exact([-1] * 10 + [0] * 26), Fraction(1, 512))

    def test_parse_and_preserve_ties(self):
        with TemporaryDirectory() as folder:
            file = Path(folder) / 'tmp.csv'
            with file.open('w', newline='') as out:
                csv.writer(out).writerows([
                    ('case', 'before', 'after', 'group'),
                    ('a', 0, 1, ' g '), ('b', 1, 0, 'g'), ('c', 0, 1, 'h')])
            counts, groups = flips.read_pairs(file, grouped=True)
            self.assertEqual(groups, {'g': 0, 'h': 1})
            self.assertEqual(counts['0', '1'], 2)
            with self.assertRaises(ValueError):
                flips.compare(file)

    def test_invalid_input(self):
        with TemporaryDirectory() as folder:
            file = Path(folder) / 'tmp.csv'
            for body in ('', 'a,0,1, ', 'a,1,0', 'a,2,1,g', 'a,1,1,g\n a,1,1,h',
                         'a,0,1,g,h', ',1,0,g'):
                file.write_text('case,before,after,group\n' + body)
                with self.assertRaises(ValueError, msg=body):
                    flips.read_pairs(file, grouped=True)


if __name__ == '__main__':
    unittest.main()
