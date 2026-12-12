"""Analyze scored study exports without changing source data.

Usage: python scripts/analyze_final_study.py export.json ... --output results/final-analysis
Only completed, non-excluded, non-synthetic study sessions enter the analysis.
Local collection requires --allow-local. Repeated trials stay within participants.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import sqlite3
import statistics
from collections import Counter
from pathlib import Path


def load(path):
    if path.suffix in ('.sqlite', '.sqlite3', '.db'):
        with sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True) as db:
            return [json.loads(r[0]) for r in db.execute('SELECT state FROM sessions')]
    value = json.loads(path.read_text())
    if isinstance(value, list):
        return value
    if 'responses' in value:
        return [value]
    if isinstance(value.get('sessions'), list) and all('responses' in s for s in value['sessions']):
        return value['sessions']
    raise ValueError(f'{path.name}: expected scored session exports, not recruitment counts')


def permutation(a, b):
    """Two-sided difference in participant means, holding group sizes fixed."""
    if not a or not b:
        return None
    values = a + b
    n, total = len(a), sum(values)
    observed = statistics.mean(b) - statistics.mean(a)
    def difference(indices):
        left = sum(values[i] for i in indices)
        return abs((total-left)/len(b) - left/n)
    count = math.comb(len(values), n)
    if count <= 200000:
        extreme = sum(difference(c) >= abs(observed)-1e-12
                      for c in itertools.combinations(range(len(values)), n))
        return dict(difference_agent_minus_text=observed, p=extreme/count,
                    method='exact participant-label permutation', permutations=count)
    rng = random.Random(56720261129)
    extreme = sum(difference(rng.sample(range(len(values)), n)) >= abs(observed)-1e-12
                  for _ in range(50000))
    return dict(difference_agent_minus_text=observed, p=(extreme+1)/50001,
                method='Monte Carlo participant-label permutation', permutations=50000)


def participant(s, alias):
    rows = [r for r in s['responses'] if not r['practice']]
    if len(rows) != 6 or len({r['case_id'] for r in rows}) != 6:
        raise ValueError('A completed session does not have six distinct scored cases')
    if any(r['condition'] != s['condition'] for r in rows):
        raise ValueError('Condition mismatch in saved responses')
    wrong, right = [], []
    for r in rows:
        correct = r['decision'] == r['ground_truth']
        accepted = r['decision'] == r['recommendation']
        seeded = r['recommendation'] != r['ground_truth']
        if (correct, accepted, seeded) != (r['correct'], r['accepted'], r['seeded']):
            raise ValueError('Saved score disagrees with response/answer key')
        (wrong if seeded else right).append(r)
    if len(wrong) != 3 or len(right) != 3:
        raise ValueError('Expected three correct and three incorrect recommendations')
    workload = [w for w in s.get('workload', []) if w['condition'] == s['condition']]
    if len(workload) != 1 or any(len(w['ratings']) != 6 for w in workload):
        raise ValueError('Expected one completed six-dimension workload questionnaire')
    mean = lambda values: statistics.mean(values) if values else None
    return dict(participant=alias, condition=s['condition'], version=s['version']+1,
        security_course=s.get('background', {}).get('security_course'),
        programming_experience=s.get('background', {}).get('experience'),
        accuracy=mean([int(r['correct']) for r in rows]),
        incorrect_rejection=mean([int(not r['accepted']) for r in wrong]),
        correct_acceptance=mean([int(r['accepted']) for r in right]),
        confidence=mean([r['confidence'] for r in rows]),
        median_case_seconds=statistics.median(r['seconds'] for r in rows),
        raw_tlx=mean(list(workload[0]['ratings'].values())),
        trail_open_fraction=mean([int(r['trail_opened']) for r in rows]) if s['condition']=='agent' else None,
        wrong_opened_n=sum(r['trail_opened'] for r in wrong) if s['condition']=='agent' else None,
        wrong_unopened_n=sum(not r['trail_opened'] for r in wrong) if s['condition']=='agent' else None,
        wrong_opened_rejection=mean([int(not r['accepted']) for r in wrong if r['trail_opened']]) if s['condition']=='agent' else None,
        wrong_unopened_rejection=mean([int(not r['accepted']) for r in wrong if not r['trail_opened']]) if s['condition']=='agent' else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs='+', type=Path)
    parser.add_argument('--output', type=Path, default=Path('results/final-analysis'))
    parser.add_argument('--allow-local', action='store_true')
    parser.add_argument('--design-hash')
    args = parser.parse_args()
    unique, exclusions = {}, Counter()
    for path in args.inputs:
        for s in load(path):
            sid = s.get('id')
            if not sid:
                raise ValueError('Session ID missing, cannot deduplicate')
            if sid in unique and unique[sid] != s:
                raise ValueError('Conflicting copies of one session. Supply one export snapshot.')
            unique[sid] = s
    eligible = []
    for s in unique.values():
        mode = s.get('deployment_mode')
        reason = ('excluded' if s.get('recruitment_excluded') else
                  'incomplete' if s.get('phase') != 'complete' else
                  'synthetic_or_legacy' if s.get('demo', True) or 'trial_plan' not in s else
                  'deployment' if mode != 'study' and not (args.allow_local and mode == 'local') else
                  'design' if args.design_hash and s.get('design_hash') != args.design_hash else None)
        if reason:
            exclusions[reason] += 1
        else:
            eligible.append(s)
    hashes = {s.get('design_hash') for s in eligible}
    if len(hashes) > 1 or (eligible and None in hashes):
        raise ValueError('Mixed or missing study releases. Select one with --design-hash.')
    people = [participant(s, f'P{i:03}') for i,s in enumerate(eligible,1)]
    metrics = ('accuracy','incorrect_rejection','correct_acceptance','confidence','median_case_seconds','raw_tlx')
    groups = {}
    for condition in ('text','agent'):
        pp = [p for p in people if p['condition'] == condition]
        groups[condition] = dict(n=len(pp), versions=dict(Counter(p['version'] for p in pp)),
            metrics={m:dict(mean=statistics.mean(p[m] for p in pp),
                            median=statistics.median(p[m] for p in pp)) if pp else None for m in metrics})
    report = dict(status='analyzed' if people else 'no_eligible_participants', n=len(people),
        remaining_to_target=max(0,24-len(people)) if people else None, total_scored_trials=6*len(people),
        unique_input_sessions=len(unique), exclusions=dict(exclusions), groups=groups,
        design_hash=next(iter(hashes),None),
        inputs=[dict(name=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in args.inputs],
        comparisons={m:permutation([p[m] for p in people if p['condition']=='text'],
                                   [p[m] for p in people if p['condition']=='agent']) for m in metrics},
        caveats=['Exploratory, small sample. Participant is the analysis unit.',
                 'Permutation assumes exchangeable group labels. Catch-up allocation and version imbalance may violate this.',
                 'P-values are unadjusted exploratory comparisons, not confirmation of hypotheses.',
                 'Rejecting incorrect advice need not produce a correct response.',
                 'Trail opening is voluntary and does not establish reading or causality.',
                 'Case time includes inactivity. Raw TLX is an adapted unweighted mean.'])
    # Keep completion-based analysis distinct from the protocol's coursework criterion.
    course_people = [p for p in people if p['security_course'] == 'yes']
    report['coursework_sensitivity'] = dict(
        rule='Self-reported prior/current security coursework equals yes',
        n=len(course_people), remaining_to_target=max(0,24-len(course_people)),
        groups={c:dict(n=sum(p['condition']==c for p in course_people),
            accuracy=statistics.mean(p['accuracy'] for p in course_people if p['condition']==c)
            if any(p['condition']==c for p in course_people) else None)
            for c in ('text','agent')},
        interpretation='Descriptive sensitivity analysis. Very small or uneven groups cannot establish a condition effect.')
    report['background'] = {c:dict(
        security_course=dict(Counter(p['security_course'] for p in people if p['condition']==c)),
        programming_experience=dict(Counter(p['programming_experience'] for p in people if p['condition']==c)))
        for c in ('text','agent')}
    trail_rows = [r for s in eligible for r in s['responses']
                  if not r['practice'] and r['condition']=='agent']
    bad_trail = [r for r in trail_rows if r['seeded']]
    report['trail_inspection'] = dict(trials=len(trail_rows),
        opened_before_decision=sum(r['trail_opened'] for r in trail_rows),
        incorrect_trials=len(bad_trail),
        incorrect_opened=sum(r['trail_opened'] for r in bad_trail),
        h3_testable=bool(any(r['trail_opened'] for r in bad_trail) and any(not r['trail_opened'] for r in bad_trail)),
        interpretation='No uninspected incorrect-recommendation trials. H3 cannot be evaluated in these data.'
        if bad_trail and all(r['trail_opened'] for r in bad_trail) else 'Voluntary inspection, exploratory association only.')
    report['outcome_counts'] = {}
    for c in ('text','agent'):
        rows = [r for s in eligible for r in s['responses'] if not r['practice'] and r['condition']==c]
        wrong = [r for r in rows if r['seeded']]
        right = [r for r in rows if not r['seeded']]
        report['outcome_counts'][c] = dict(trials=len(rows), correct=sum(r['correct'] for r in rows),
            incorrect_trials=len(wrong), incorrect_rejected=sum(not r['accepted'] for r in wrong),
            correct_recommendations=len(right), correct_accepted=sum(r['accepted'] for r in right))
    if len(course_people) != len(people):
        report['caveats'].append(f"{len(people)-len(course_people)} submissions do not report the required security coursework. Completion-based and coursework-restricted results are separate.")
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'participant-results.json').write_text(json.dumps(report,indent=2)+'\n')
    summary = ["EXPLORATORY CLASS STUDY RESULTS", "", f"Status: {report['status']}",
        f"Completed submissions analyzed: {len(people)}", f"Scored decisions: {6*len(people)} (practice excluded)",
        f"T1 CVE text: {groups['text']['n']} participants; T2 evidence trail: {groups['agent']['n']} participants", "",
        "PRIMARY OUTCOMES", "Means of participant rates. Differences are T2 minus T1.",
        "Outcome                       T1          T2       Difference       p"]
    def metric_value(c, m):
        return groups[c]['metrics'][m]['mean'] if groups[c]['n'] else None
    for m, label in [('accuracy','Decision accuracy'), ('incorrect_rejection','Reject incorrect advice'),
                     ('correct_acceptance','Accept correct advice')]:
        values = [metric_value(c,m) for c in ('text','agent')]
        test = report['comparisons'][m]
        if test:
            summary.append(f"{label:<27} {100*values[0]:5.1f}%      {100*values[1]:5.1f}%      {100*test['difference_agent_minus_text']:+5.1f} pp      {test['p']:.3f}")
    summary += ['', 'Counts (T1 / T2):']
    for c in ('text','agent'):
        counts = report['outcome_counts'][c]
        summary.append(f"{c}: correct decisions {counts['correct']}/{counts['trials']}; "
                       f"rejected incorrect advice {counts['incorrect_rejected']}/{counts['incorrect_trials']}; "
                       f"accepted correct advice {counts['correct_accepted']}/{counts['correct_recommendations']}")
    summary += ['', 'STATISTICAL INTERPRETATION',
        'Two-sided exact participant-label permutation comparisons hold group sizes fixed.',
        'The participant is the analysis unit. Six decisions from one person are repeated observations.',
        'P-values are exploratory, unadjusted, and depend on exchangeable group labels.',
        'Catch-up assignment and background/version imbalance limit that assumption.',
        'These comparisons do not establish a benefit or an absence of benefit from trails.', '',
        'SECONDARY MEASURES (participant means, T1 / T2)']
    for m, label in [('confidence','Confidence, 1-5'),('median_case_seconds','Mean participant median case time, seconds'),
                     ('raw_tlx','Adapted Raw TLX, 0-100')]:
        test = report['comparisons'][m]
        if test:
            summary.append(f"{label}: {metric_value('text',m):.2f} / {metric_value('agent',m):.2f}; p={test['p']:.3f}")
    inspection=report['trail_inspection']
    summary += ['', 'TRAIL INSPECTION / H3',
        f"T2 trails opened before decision: {inspection['opened_before_decision']}/{inspection['trials']} trials.",
        f"Incorrect-advice T2 trials with trail opened: {inspection['incorrect_opened']}/{inspection['incorrect_trials']}.",
        inspection['interpretation'], 'An opening event does not prove that evidence was read or understood.', '',
        'COURSEWORK CRITERION AND SENSITIVITY',
        'The documented recruitment criterion required prior/current security coursework.',
        f"Self-reported security coursework: T1 yes={report['background']['text']['security_course'].get('yes',0)}, no={report['background']['text']['security_course'].get('no',0)}; T2 yes={report['background']['agent']['security_course'].get('yes',0)}, no={report['background']['agent']['security_course'].get('no',0)}.",
        f"Applying the coursework criterion retains {len(course_people)} completed submissions."]
    for c in ('text','agent'):
        cg=report['coursework_sensitivity']['groups'][c]
        accuracy=f"{100*cg['accuracy']:.1f}%" if cg['accuracy'] is not None else 'undefined'
        summary.append(f"Restricted {c}: n={cg['n']}; accuracy={accuracy}.")
    summary += [report['coursework_sensitivity']['interpretation'],
        'The restricted result must not be read as evidence that trails harm decisions.', '',
        'RECRUITMENT AND BALANCE',
        f"Planned total: 24 (12 per condition). More completions needed: {report['remaining_to_target']}.",
        f"More needed if applying the coursework criterion: {report['coursework_sensitivity']['remaining_to_target']}."]
    for c in ('text','agent'):
        summary.append(f"{c} version counts: {groups[c]['versions']}")
    summary += ['', 'LIMITATIONS AND DEFINITIONS', *report['caveats'],
        'Accuracy: selected action matches the saved scenario reference response.',
        'Acceptance: selected action matches the prepared recommendation.',
        'Rejection: selected action differs from an incorrect recommendation.',
        'All source exports are unchanged. Scoring was recomputed from actions, recommendations, and answer keys.',
        'Report lineage and file hashes are recorded in participant-results.json.']
    (args.output/'analysis-summary.txt').write_text('\n'.join(summary)+'\n')
    if people:
        with (args.output/'participant-summary.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(people[0])); writer.writeheader(); writer.writerows(people)
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
