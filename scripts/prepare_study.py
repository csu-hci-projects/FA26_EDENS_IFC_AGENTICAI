"""Initialize private preparation packets or check their evidence hashes.

This tool does not activate participant materials or certify researcher approval.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'data/private/preparation'


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not path.exists():
        with path.open('x') as stream:
            stream.write(data)
        path.chmod(0o600)


def initialize():
    candidates = json.loads((ROOT / 'data/private/candidate_trials.json').read_text())['trials']
    library = json.loads((ROOT / 'data/annotations/library.json').read_text())
    by_id = {c['cve_id']: c for c in library['cases']}
    for c in candidates:
        folder = BASE / c['cve_id']
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)
        folder.chmod(0o700)
        raw = by_id[c['cve_id']]
        material = dict(cve_id=c['cve_id'], revision='draft-01', status='draft_not_activated',
            scenario_kind='hypothetical_deployment_using_upstream_code',
            upstream_snapshot=None, deployment_config_evidence=None,
            shared_participant_context=None, cve_description=raw['description'],
            text_condition_finding=None, agent_condition_finding=None,
            agent_trail=[], analysis_provenance=None,
            unresolved_facts=[], ground_truth=None)
        write_new(folder / 'material.json', json.dumps(material, indent=2)+'\n')
        write_new(folder / 'researcher-plan.json', json.dumps(c, indent=2)+'\n')
        rubric = f'''# {c['cve_id']} researcher rubric draft

Not an adjudicated answer. Do not include this file in an independent review packet.

Proposed deployment scenario: {c['proposed_scenario']}
Proposed response to test: {c['proposed_response']}
Reason to include: {c['selection_reason']}

## Required evidence

- Exact product/edition, upstream commit, code file locations, advisory capture and retrieval date.
- Explicit deployment/configuration facts and the origin of each fact (upstream, authored scenario, actual observation, or unknown).
- Whether the affected route is reachable by the relevant actor and which checks apply.
- What the selected response accomplishes and why the other two responses are less appropriate.

## Draft decision rules

Update/remediate: the evidence establishes an applicable vulnerability with insufficient protection. "Remediate" includes an adequate mitigation; a version upgrade is not the only possible response.
Ignore: close this specific alert because complete scenario evidence establishes it is fixed or inapplicable. Do not generalize to the security of the entire application.
Investigate further: a named missing fact could change the applicable response. State exactly what to inspect next. If the evidence already proves an affected reachable path, uncertainty about incidental details does not justify delaying remediation.

## Researcher completion fields

- Evidence identifiers supporting the intended answer:
- Reason update is/is not defensible:
- Reason ignore is/is not defensible:
- Reason investigate is/is not defensible:
- Alternative reasonable interpretations:
- Revision needed to make one answer defensible:
- Independent reviews and adjudication references:

If two choices are reasonable, revise the material or explicitly score multiple acceptable responses. The current prototype assumes one answer, so do not activate an ambiguous case without changing its scoring.
'''
        write_new(folder / 'rubric.md', rubric)
        for who in ('reese', 'pi'):
            review = dict(cve_id=c['cve_id'], reviewer=who, packet_revision=None,
                          packet_sha256=None, completed_at=None, decision=None,
                          evidence_ids=[], rationale=None, alternatives_rejected=None,
                          ambiguous=None, missing_evidence=[],
                          viewed_other_reviewer_or_proposed_answer=None)
            write_new(folder / 'reviews' / f'{who}.json', json.dumps(review, indent=2)+'\n')
        write_new(folder / 'adjudication.json', json.dumps(dict(cve_id=c['cve_id'], packet_revision=None,
             reese_review_sha256=None, pi_review_sha256=None, agreed_response=None,
             disagreement_summary=None, resolution_evidence=[], rationale=None,
             agreed_by=[], agreed_at=None, material_revision_required=None), indent=2)+'\n')
        write_new(folder / 'pilot-notes.md', f'''# {c['cve_id']} pilot notes

No pilot has been run.

- Packet revision and run identifier:
- Tester code (no direct identifier):
- Decision / confidence / time:
- Trail opened, if available:
- Comprehension or terminology issues:
- Was the rubric defensible from the information shown?
- UI/logging failures:
- Any unintended clue to recommendation correctness:
- Required revisions and whether review must be repeated:
''')
    print(f'Initialized or preserved {len(candidates)} private preparation folders. Existing files were not overwritten.')


def check(base=BASE):
    failures = []
    folders = sorted(p for p in base.glob('CVE-*') if p.is_dir())
    for folder in folders:
        manifest = folder / 'evidence/manifest.json'
        count = 0
        if manifest.exists():
            data = json.loads(manifest.read_text())
            for record in data['files']:
                path = (manifest.parent / record['path']).resolve()
                if not path.is_relative_to(manifest.parent.resolve()):
                    failures.append(f'{folder.name}: evidence path escapes folder')
                    continue
                if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
                    failures.append(f'{folder.name}: missing or changed {record["path"]}')
                else:
                    count += 1
        packet = folder / 'review-packet-manifest.json'
        if packet.exists():
            data = json.loads(packet.read_text())
            digest = hashlib.sha256(json.dumps(data['files'], sort_keys=True, separators=(',', ':')).encode()).hexdigest()
            if digest != data['packet_sha256']:
                failures.append(f'{folder.name}: review manifest changed')
            for record in data['files']:
                path = (folder / record['path']).resolve()
                if not path.is_relative_to(folder.resolve()) or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
                    failures.append(f'{folder.name}: review packet changed: {record["path"]}')
        print(f'{folder.name}: {count} evidence files verified; researcher review/pilot must be inspected separately')
    for failure in failures:
        print('FAIL:', failure)
    return failures


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('init', 'check'))
    args = parser.parse_args()
    os.umask(0o077)
    if args.command == 'init':
        initialize()
    else:
        raise SystemExit(1 if check() else 0)
