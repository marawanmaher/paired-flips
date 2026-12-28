"""Compare binary correctness on independent pairs or grouped variants."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from pathlib import Path


def compare(path):
    return read_pairs(path, grouped=False)[0]


def read_pairs(path, grouped):
    seen, cells, groups = set(), Counter(), Counter()
    header = ['case', 'before', 'after'] + (['group'] if grouped else [])
    with Path(path).open(encoding='utf-8-sig', newline='') as source:
        rows = csv.reader(source)
        if next(rows, None) != header:
            raise ValueError('expected ' + ','.join(header))
        for row in rows:
            if len(row) != len(header) or not row[0].strip() or row[0].strip() in seen:
                raise ValueError(f'missing or duplicate case, or malformed row at line {rows.line_num}')
            if any(v not in ('0', '1') for v in row[1:3]):
                raise ValueError(f'expected 0 or 1 at line {rows.line_num}')
            seen.add(row[0].strip())
            cells[tuple(row[1:3])] += 1
            if grouped:
                group = row[3].strip()
                if not group:
                    raise ValueError(f'missing group at line {rows.line_num}')
                groups[group] += int(row[2]) - int(row[1])
    if not seen:
        raise ValueError('no observations')
    return cells, groups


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


def grouped_exact(changes):
    """Two-sided sign-flip test on integer group totals, conditional on magnitudes."""
    values = [d for d in changes if d]
    observed = abs(sum(values))
    if not observed:
        return Fraction(1)
    weights = [abs(d) for d in values]
    if min(weights) == max(weights):
        gains = sum(d > 0 for d in values)
        return exact(gains, len(values) - gains)

    # For total magnitude S, a subset of weight k assigned negative signs
    # gives signed sum S - 2*k. Count the upper tail and double by symmetry.
    bound = (sum(weights) - observed) // 2
    ways = [1] + [0] * bound
    reachable = 0
    for w in weights:
        reachable = min(bound, reachable + w)
        for k in range(reachable, w - 1, -1):
            ways[k] += ways[k - w]
    return Fraction(2 * sum(ways), 2 ** len(weights))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_file')
    parser.add_argument('--grouped', action='store_true',
                        help='require a group column and swap entire groups together')
    args = parser.parse_args()
    try:
        c, groups = read_pairs(args.csv_file, args.grouped)
    except (OSError, ValueError, csv.Error) as err:
        parser.error(str(err))
    n = sum(c.values())
    gains, losses = c['0', '1'], c['1', '0']
    print(f'Cases {n} | gains {gains} | losses {losses}')
    print('Both correct', c['1', '1'], '| both wrong', c['0', '0'])
    print(f'Change {100*(gains-losses)/n:+.2f} percentage points')
    if args.grouped:
        print(f'Groups {len(groups)} | nonzero changes {sum(d != 0 for d in groups.values())}')
        p = float(grouped_exact(groups.values()))
        method = 'group sign-flip'
    else:
        p = float(exact(gains, losses))
        method = 'McNemar'
    print(f'Exact two-sided {method} p', f'{p:.9g}' if p else '< 1e-300')


if __name__ == '__main__':
    main()
