"""Recompute the paper's result tables and accuracy plot from shared data."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from statistics import mean

from backend.annotations import use_project_reference
from scripts.analyze_final_study import permutation


PRIMARY = (
    ('accuracy', 'Decision accuracy', 6),
    ('incorrect_rejection', 'Rejected incorrect advice', 3),
    ('correct_acceptance', 'Accepted correct advice', 3),
)
SECONDARY = (
    ('confidence', 'Confidence (1--5)'),
    ('median_case_seconds', 'Median case time (s)'),
    ('raw_tlx', 'Adapted Raw TLX (0--100)'),
)
BENCHMARK = (
    ('language', 'Language'),
    ('domain', 'Domain'),
    ('security_violation', 'Security violation'),
    ('flow_type', 'Flow type'),
    ('information_source', 'Information source'),
    ('information_sink', 'Information sink'),
    ('vulnerability_class', 'Vulnerability class'),
    ('ifc_relevant', 'IFC relevance'),
)


def write_rows(path, rows):
    path.write_text(''.join(' & '.join(row) + r' \\' + '\n' for row in rows), encoding='utf-8')


def accuracy_plot(groups):
    lines = [
        r'\setlength{\unitlength}{0.85pt}',
        r'\begin{picture}(348,110)',
        r'\put(70,26){\line(1,0){240}}',
        r'\multiput(70,24)(40,0){7}{\line(0,1){4}}',
    ]
    for score in range(7):
        lines.append(rf'\put({70 + score * 40},15){{\makebox(0,0){{{score}}}}}')
    lines.append(r'\put(190,2){\makebox(0,0){Correct decisions out of six}}')
    for label, height in (('T1 Text', 79), ('T2 Trail', 48)):
        lines.append(rf'\put(60,{height}){{\makebox(0,0)[r]{{{label}}}}}')
    for height in (79, 48):
        lines.append(rf'\put(70,{height}){{\line(1,0){{240}}}}')
    for group, height in zip(groups, (79, 48)):
        counts = Counter(round(float(person['accuracy']) * 6) for person in group)
        for score, count in sorted(counts.items()):
            for index in range(count):
                x = 70 + score * 40
                y = height + (2 * index - count + 1) * 5
                lines.append(rf'\put({x},{y}){{\circle*{{7}}}}')
    return '\n'.join([*lines, r'\end{picture}', ''])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--participants', type=Path,
                        default=Path('results/final-analysis/participant-summary.csv'))
    parser.add_argument('--annotations', type=Path, default=Path('data/annotations/library.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()

    with args.participants.open(newline='', encoding='utf-8') as source:
        people = list(csv.DictReader(source))
    if {row['condition'] for row in people} != {'text', 'agent'}:
        raise ValueError('The participant summary must contain both study conditions.')
    groups = tuple([row for row in people if row['condition'] == condition]
                   for condition in ('text', 'agent'))
    primary_rows = []
    secondary_rows = []
    for field, label, trials in PRIMARY:
        t1, t2 = ([float(row[field]) for row in group] for group in groups)
        test = permutation(t1, t2)
        cells = [f'{100 * mean(values):.1f}\\% ({round(sum(values) * trials)}/{len(values) * trials})'
                 for values in (t1, t2)]
        difference = 100 * test['difference_agent_minus_text']
        primary_rows.append((label, *cells, f'${difference:+.1f}$', f"{test['p']:.3f}".lstrip('0')))
    for field, label in SECONDARY:
        t1, t2 = ([float(row[field]) for row in group] for group in groups)
        p = permutation(t1, t2)['p']
        secondary_rows.append((label, f'{mean(t1):.2f}', f'{mean(t2):.2f}', f'{p:.3f}'.lstrip('0')))

    library = use_project_reference(json.loads(args.annotations.read_text(encoding='utf-8')))
    benchmark_rows = []
    for field, label in BENCHMARK:
        metric = library['agreement'][field]
        kappa = metric['kappa']
        benchmark_rows.append((label, f"{metric['agreements']}/{metric['n']}",
                               'undefined' if kappa is None else f'{kappa:.3f}'.lstrip('0')))

    args.output.mkdir(parents=True, exist_ok=True)
    write_rows(args.output / 'primary-rows.tex', primary_rows)
    write_rows(args.output / 'secondary-rows.tex', secondary_rows)
    write_rows(args.output / 'benchmark-rows.tex', benchmark_rows)
    (args.output / 'accuracy-plot.tex').write_text(accuracy_plot(groups), encoding='utf-8')
    print(f'Recomputed paper results for {len(groups[0])} T1 and {len(groups[1])} T2 participants.')


if __name__ == '__main__':
    main()
