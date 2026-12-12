import unittest
from backend.annotations import FIELDS, agreement, build_library


def observation(who, cve='CVE-2025-1234', value='A', **changes):
    raw = dict.fromkeys(FIELDS, value)
    raw.update(changes)
    return dict(cve_id=cve, annotator=who, raw=raw, sheet='Cases', row=3, source_id=who)


class AnnotationTests(unittest.TestCase):
    def test_known_kappa(self):
        result = agreement([('yes', 'yes'), ('yes', 'yes'), ('no', 'no'), ('no', 'yes')])
        self.assertEqual(result['observed'], .75)
        self.assertEqual(result['expected'], .5)
        self.assertEqual(result['kappa'], .5)

    def test_missing_unknown_and_degenerate(self):
        result = agreement([(None, 'A'), (' ', 'A'), ('Unknown', 'Unknown'), ('Unclear', 'Unknown')])
        self.assertEqual(result['n'], 2)
        self.assertEqual(result['excluded_missing'], 2)
        self.assertEqual(result['kappa'], 0)
        self.assertIsNone(agreement([('A', 'A')])['kappa'])
        self.assertIsNone(agreement([])['kappa'])
        self.assertEqual(agreement([(' A ', 'A')])['observed'], 1)

    def test_duplicate_and_unpaired(self):
        rows = [observation('reese'), observation('pi'), observation('pi'),
                observation('reese', cve='CVE-2025-5678')]
        result = build_library([], rows)
        self.assertEqual(result['summary']['unique_cves'], 2)
        self.assertEqual(result['summary']['matched_cves'], 1)
        self.assertEqual(result['summary']['duplicate_rows'], 1)
        self.assertEqual(result['agreement']['language']['n'], 1)
        self.assertEqual(len(result['cases'][0]['observations']['pi']), 2)
        self.assertFalse(result['cases'][0]['trial_ready'])

    def test_conflicting_duplicates_not_arbitrarily_selected(self):
        rows = [observation('reese'), observation('pi'), observation('pi', language='B')]
        result = build_library([], rows)
        self.assertEqual(result['summary']['conflicting_cves'], 1)
        self.assertIsNone(result['cases'][0]['annotations']['pi']['language'])
        self.assertEqual(result['agreement']['language']['excluded_conflicts'], 1)
        self.assertEqual(result['agreement']['domain']['n'], 1)


if __name__ == '__main__':
    unittest.main()
