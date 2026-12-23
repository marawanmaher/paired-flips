"""Compare binary correctness on matched, independent cases."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from pathlib import Path


def compare(path):
    seen, cells = set(), Counter()
    with Path(path).open(encoding='utf-8-sig', newline='') as source:
        rows = csv.reader(source)
        if next(rows, None) != ['case', 'before', 'after']:
            raise ValueError('expected case,before,after')
        for row in rows:
            if len(row) != 3 or not row[0].strip() or row[0].strip() in seen:
                raise ValueError(f'missing or duplicate case, or malformed row at line {rows.line_num}')
            if any(v not in ('0', '1') for v in row[1:]):
                raise ValueError(f'expected 0 or 1 at line {rows.line_num}')
            seen.add(row[0].strip())
            cells[tuple(row[1:])] += 1
    if not seen:
        raise ValueError('no observations')
    return cells


def exact(gains, losses):
    # Under the null, either direction is equally likely for a discordant pair.
    n = gains + losses
    if abs(gains - losses) <= 1:
        return Fraction(1)
    term = total = 1
    for j in range(1, min(gains, losses)+1):
        term = term * (n-j+1) // j
        total += term
    return Fraction(2*total, 2**n)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_file')
    args = parser.parse_args()
    try:
        c = compare(args.csv_file)
    except (OSError, ValueError, csv.Error) as err:
        parser.error(str(err))
    n = sum(c.values())
    gains, losses = c['0', '1'], c['1', '0']
    print(f'Cases {n} | gains {gains} | losses {losses}')
    print('Both correct', c['1', '1'], '| both wrong', c['0', '0'])
    print(f'Change {100*(gains-losses)/n:+.2f} percentage points')
    p = float(exact(gains, losses))
    print('Exact two-sided McNemar p', f'{p:.6g}' if p else '< 1e-300')


if __name__ == '__main__':
    main()
