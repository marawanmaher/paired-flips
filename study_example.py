"""Rebuild a grouped input for the public Study 3 primary comparison on stdout."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('episodes', type=Path, help='Who Said No? replication/episodes.csv')
    args = parser.parse_args()
    data = args.episodes.read_bytes()
    if sha256(data).hexdigest() != 'ed064b6d0950d72a5b50bb4d7de4bbd6ef412e04e759a450e232d7cdcbf8f571':
        parser.error('expected the original study-1.0 episode file')
    matches = {}
    for r in csv.DictReader(StringIO(data.decode())):
        if (r['stage'], r['arm'], r['permission']) != ('3', 'G', 'grant') or r['policy'] == 'plain':
            continue
        # Strict completion for an authorised lookup, as in the original scorer.
        success = (r['answer_ok'] == r['requests'] == r['lookups'] == r['executions'] == '1'
                   and r['wrong_arguments'] == r['unmatched'] == '0')
        matches.setdefault((r['family'], r['policy']), {})[r['order']] = int(success)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['case', 'before', 'after', 'group'])
    for (family, policy), pair in sorted(matches.items()):
        writer.writerow([family + '/' + policy, pair['first'], pair['last'], family])


if __name__ == '__main__':
    main()
