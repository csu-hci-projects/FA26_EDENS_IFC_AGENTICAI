"""Checks for the final study analysis, using fictional data only."""
import copy
import unittest
from scripts.analyze_final_study import participant, permutation


def fictional_session():
    rows = []
    for i in range(6):
        seeded = i < 3
        rows.append(dict(case_id=f'FICTIONAL-{i}', practice=False, condition='agent',
            decision='investigate', ground_truth='update',
            recommendation='ignore' if seeded else 'update', seeded=seeded,
            correct=False, accepted=False, confidence=3, seconds=20, trail_opened=True))
    return dict(responses=rows, condition='agent', version=0,
        workload=[dict(condition='agent', ratings=dict(mental=50, physical=0,
            temporal=25, performance=75, effort=50, frustration=25))])


class FinalAnalysisTests(unittest.TestCase):
    def test_rejecting_wrong_advice_is_not_accuracy(self):
        result = participant(fictional_session(), 'P001')
        self.assertEqual(result['accuracy'], 0)
        self.assertEqual(result['incorrect_rejection'], 1)
        self.assertEqual(result['correct_acceptance'], 0)

    def test_duplicate_case_and_score_tampering_rejected(self):
        original = fictional_session()
        s = copy.deepcopy(original)
        s['responses'][1]['case_id'] = s['responses'][0]['case_id']
        with self.assertRaises(ValueError):
            participant(s, 'P001')
        s = copy.deepcopy(original)
        s['responses'][0]['correct'] = True
        with self.assertRaises(ValueError):
            participant(s, 'P001')

    def test_known_two_sided_participant_permutation(self):
        result = permutation([0, 0], [1, 1])
        self.assertEqual(result['permutations'], 6)
        self.assertAlmostEqual(result['p'], 2 / 6)
        self.assertEqual(result['difference_agent_minus_text'], 1)
        self.assertIsNone(permutation([], [1]))

    def test_post_case_trail_does_not_replace_saved_predecision_measure(self):
        s = fictional_session()
        for r in s['responses']:
            r['trail_opened'] = False
        s['events'] = [dict(phase='confidence', event='open')]
        result = participant(s, 'P001')
        self.assertEqual(result['trail_open_fraction'], 0)


if __name__ == '__main__':
    unittest.main()
