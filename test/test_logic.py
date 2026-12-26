import os
import sys
import unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from packguard.logic import parse_command, verify

ORDER = {'bottle': 2, 'apple': 1}


class TestLogic(unittest.TestCase):
    def test_voice_order(self):
        for text in ('Add two bottles and one apple.', '2 bottles, an apple'):
            self.assertEqual(parse_command(text), ('order', ORDER))

    def test_commands(self):
        self.assertEqual(parse_command('Check again.')[0], 'check')
        self.assertEqual(parse_command('Yes.')[0], 'confirm')

    def test_invalid(self):
        for text in ('', 'hello', 'two mangoes', 'add bottles', 'two bottles and three',
                     'do not add two apples',
                     'sorry please repeat for example off two bottles and one awful'):
            self.assertEqual(parse_command(text)[0], 'invalid', text)

    def test_correct(self):
        self.assertTrue(verify(ORDER, dict(ORDER))[0])

    def test_discrepancies(self):
        cases = [({'bottle': 1, 'apple': 1}, {'bottle': 1}, {}),
                 ({'bottle': 3, 'apple': 1}, {}, {'bottle': 1}),
                 ({'bottle': 2, 'orange': 1}, {'apple': 1}, {'orange': 1}),
                 ({'bottle': 1, 'apple': 2, 'orange': 1}, {'bottle': 1},
                  {'apple': 1, 'orange': 1})]
        for detected, missing, excess in cases:
            self.assertEqual(verify(ORDER, detected)[:3], (False, missing, excess))

    def test_discrepancy_message_reports_counts_and_guidance(self):
        message = verify(ORDER, {'bottle': 1, 'apple': 1})[3]
        self.assertIn('Expected: two bottles and one apple', message)
        self.assertIn('detected: one bottle and one apple', message)
        self.assertIn('Missing: one bottle.', message)
        self.assertIn('Please add one bottle. Then say check again.', message)


if __name__ == '__main__':
    unittest.main()
