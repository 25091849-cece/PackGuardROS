import os
import sys
import unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from packguard.captions import append_captions


class TestCaptions(unittest.TestCase):
    def test_adds_caption_panel_below_frame(self):
        frame = np.zeros((100, 320, 3), dtype=np.uint8)
        displayed = append_captions(frame, 'add an apple', 'Say confirm or cancel.')
        self.assertEqual(displayed.shape[1], frame.shape[1])
        self.assertGreater(displayed.shape[0], frame.shape[0])
        np.testing.assert_array_equal(displayed[:frame.shape[0]], frame)

    def test_empty_captions_leave_frame_unchanged(self):
        frame = np.zeros((100, 320, 3), dtype=np.uint8)
        self.assertIs(append_captions(frame), frame)


if __name__ == '__main__':
    unittest.main()
