"""Helpers for displaying speech and PackGuard responses below the camera image."""
import cv2
import numpy as np


def append_captions(frame, voice_text='', response_text=''):
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.55
    max_width = max(frame.shape[1] - 20, 1)
    lines = []
    for label, text in (('You', voice_text), ('PackGuard', response_text)):
        words = text.strip().split()
        if not words:
            continue
        line = label + ':'
        for word in words:
            candidate = line + ' ' + word
            width = cv2.getTextSize(candidate, font, font_scale, 1)[0][0]
            if width > max_width and line != label + ':':
                lines.append(line)
                line = '  ' + word
            else:
                line = candidate
        lines.append(line)

    if not lines:
        return frame

    line_height = 28
    panel_height = 12 + line_height * len(lines)
    panel = np.zeros((panel_height, frame.shape[1], frame.shape[2]), dtype=frame.dtype)
    for index, line in enumerate(lines):
        baseline = 22 + line_height * index
        cv2.putText(panel, line, (10, baseline), font, font_scale,
                    (255, 255, 255), 1, cv2.LINE_AA)
    return np.concatenate((frame, panel), axis=0)
