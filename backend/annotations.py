"""Annotation alignment and nominal agreement, independent of participant scoring."""
from collections import Counter, defaultdict
from copy import deepcopy

FIELDS = ('language', 'domain', 'security_violation', 'flow_type',
          'information_source', 'information_sink', 'vulnerability_class', 'ifc_relevant')


def label(value):
    """Trim outer whitespace only. Unknown/Unclear are meaningful categories."""
    return str(value).strip() if value is not None and str(value).strip() else None


def agreement(pairs, reference_name='pi'):
    complete = [(label(a), label(b)) for a, b in pairs if label(a) is not None and label(b) is not None]
    n = len(complete)
    left, right = Counter(a for a, _ in complete), Counter(b for _, b in complete)
    matches = sum(a == b for a, b in complete)
    observed = matches / n if n else None
    expected = sum(left[k] * right[k] for k in left) / (n * n) if n else None
    kappa = (observed - expected) / (1 - expected) if n and expected != 1 else None
    return dict(n=n, excluded_missing=len(pairs)-n, agreements=matches,
                observed=observed, expected=expected, kappa=kappa,
                undefined_reason='No complete pairs' if not n else 'No category variation (expected agreement = 1)' if expected == 1 else None,
                categories=sorted(left.keys() | right.keys()),
                confusion=[dict(reese=a, **{reference_name: b}, count=count) for (a, b), count in sorted(Counter(complete).items())])


def use_project_reference(library):
    """Compare Reese to the user's finalized reference; retain raw agreement."""
    library.setdefault('source_agreement', deepcopy(library['agreement']))
    library.setdefault('source_summary', dict(library['summary']))
    paired = []
    for case in library['cases']:
        case.setdefault('source_differences', list(case['differences']))
        reference = case.get('project_classification')
        case['reference_matched'] = reference is not None and 'reese' in case['annotations']
        if not case['reference_matched']:
            case['differences'] = []
            case['status'] = 'unpaired'
            continue
        paired.append(case)
        case['differences'] = [f for f in FIELDS if label(case['annotations']['reese'][f]) != label(reference[f])]
        case['status'] = 'needs_review' if (case['differences'] or case['conflicts'].get('reese') or case['metadata_conflicts']) else 'labels_agree'
    for field in FIELDS:
        eligible = [c for c in paired if field not in c['conflicts'].get('reese', [])]
        metric = agreement([(c['annotations']['reese'][field], c['project_classification'][field]) for c in eligible], 'project_corrected')
        metric['excluded_conflicts'] = len(paired) - len(eligible)
        library['agreement'][field] = metric
    library['summary']['matched_cves'] = len(paired)
    library['summary']['disagreements'] = sum(bool(c['differences']) for c in paired)
    library['agreement_comparison'] = dict(candidate='reese', reference='project_classification',
        reference_label='Project corrected', reference_role='Finalized classification ground truth')
    library['method'] = ('Unweighted nominal Cohen kappa per field comparing Reese ratings with Project corrected '
        'on unique CVE IDs. This is agreement against the finalized reference, not independent inter-annotator '
        'reliability. Blank pairs and conflicting Reese duplicate ratings are excluded per field. Unknown and '
        'Unclear remain categories. No pooled kappa. Source agreement is retained separately; Random 20 is excluded.')
    return library


def build_library(sources, observations):
    grouped = defaultdict(lambda: defaultdict(list))
    for obs in observations:
        grouped[obs['cve_id']][obs['annotator']].append(obs)
    cases = []
    for cve_id, people in sorted(grouped.items()):
        annotations, duplicates, conflicts = {}, {}, {}
        for who, rows in people.items():
            # A repeated sheet row is not an independent rating. Retain every provenance entry.
            values = {field: {label(r['raw'].get(field)) for r in rows} for field in FIELDS}
            conflicts[who] = [field for field, variants in values.items() if len(variants) > 1]
            annotations[who] = {field: next(iter(variants)) if len(variants) == 1 else None for field, variants in values.items()}
            duplicates[who] = len(rows) - 1
        matched = 'reese' in people and 'pi' in people
        differences = [f for f in FIELDS if matched and annotations['reese'][f] != annotations['pi'][f]]
        raw = people.get('reese', people.get('pi'))[0]['raw']
        metadata_conflicts = [f for f in ('raw_description', 'project_name')
                              if len({label(r['raw'].get(f)) for rows in people.values() for r in rows}) > 1]
        cases.append(dict(cve_id=cve_id, project=raw.get('project_name'), description=raw.get('raw_description'),
                          severity=raw.get('cve_severity'), annotations=annotations, observations=dict(people),
                          duplicate_rows=duplicates, conflicts=conflicts, metadata_conflicts=metadata_conflicts,
                          matched=matched, differences=differences, status='needs_review' if matched and
                          (differences or any(conflicts.values()) or metadata_conflicts) else 'labels_agree' if matched else 'unpaired',
                          trial_ready=False))
    matched = [c for c in cases if c['matched']]
    metrics = {}
    for field in FIELDS:
        eligible = [c for c in matched if not any(field in fs for fs in c['conflicts'].values())]
        metrics[field] = agreement([(c['annotations']['reese'][field], c['annotations']['pi'][field]) for c in eligible])
        metrics[field]['excluded_conflicts'] = len(matched) - len(eligible)
    return dict(schema_version='1.0', sources=sources, fields=list(FIELDS), cases=cases, agreement=metrics,
                summary=dict(unique_cves=len(cases), matched_cves=len(matched),
                             reese_only=sum('pi' not in c['annotations'] for c in cases),
                             pi_only=sum('reese' not in c['annotations'] for c in cases),
                             disagreements=sum(bool(c['differences']) for c in matched),
                             duplicate_rows=sum(sum(c['duplicate_rows'].values()) for c in cases),
                             conflicting_cves=sum(any(c['conflicts'].values()) for c in cases)),
                method='Unweighted nominal Cohen kappa per field on unique matched CVE IDs. Outer whitespace is trimmed; case and categories are preserved. Blank pairs and conflicting duplicate ratings are excluded per field. Unknown and Unclear are categories. No pooled kappa and no adjudication are performed.')
