#!/usr/bin/env python3
"""Continuously transcribes speech with Faster-Whisper and publishes commands."""
import queue
import threading
import time
from collections import deque

import numpy as np
import rospy
import sounddevice as sd
from std_msgs.msg import Bool, String
from faster_whisper import WhisperModel
from packguard.logic import parse_command

RATE = 16000
BLOCK_SIZE = 1600
audio_queue = queue.Queue()
audio_lock = threading.Lock()
tts_active = False
speech_generation = 0
mute_until = 0.0


def audio_callback(indata, _frames, _time_info, status):
    if status:
        rospy.logwarn_throttle(5, 'Audio input status: %s', status)
    data = bytes(indata)
    with audio_lock:
        if not tts_active and time.monotonic() >= mute_until:
            audio_queue.put((speech_generation, data))


def clear_audio_queue():
    while True:
        try:
            audio_queue.get_nowait()
        except queue.Empty:
            return


def on_tts_active(msg):
    global tts_active, speech_generation, mute_until
    with audio_lock:
        tts_active = msg.data
        speech_generation += 1
        if not tts_active:
            mute_until = time.monotonic() + 0.4
        clear_audio_queue()


def main():
    rospy.init_node('speech_recognition_node')
    model_size = rospy.get_param('~model_size', 'base.en')
    model = WhisperModel(model_size, device='cpu', compute_type='int8')
    command_pub = rospy.Publisher('/packguard/voice_command', String, queue_size=5)
    caption_pub = rospy.Publisher('/packguard/voice_caption', String, queue_size=5)
    rospy.Subscriber('/packguard/tts_active', Bool, on_tts_active)
    audio_device = rospy.get_param('~audio_device', None)
    voice_threshold = rospy.get_param('~voice_threshold', 500)
    silence_seconds = rospy.get_param('~silence_seconds', 0.8)
    max_utterance_seconds = rospy.get_param('~max_utterance_seconds', 8.0)
    rospy.loginfo('faster-whisper is listening for PackGuard voice commands')

    with sd.RawInputStream(samplerate=RATE, blocksize=BLOCK_SIZE, dtype='int16',
                           channels=1, callback=audio_callback, device=audio_device):
        generation = speech_generation
        pre_roll = deque(maxlen=2)
        utterance = []
        speech_started_at = None
        last_voice_at = None
        while not rospy.is_shutdown():
            try:
                frame_generation, data = audio_queue.get(timeout=0.5)
            except queue.Empty:
                continue
            with audio_lock:
                muted = (tts_active or frame_generation != speech_generation or
                         time.monotonic() < mute_until)
            if muted:
                continue
            if frame_generation != generation:
                generation = frame_generation
                pre_roll.clear()
                utterance.clear()
                speech_started_at = last_voice_at = None

            samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
            rms = float(np.sqrt(np.mean(samples * samples)))
            now = time.monotonic()
            if rms >= voice_threshold:
                if speech_started_at is None:
                    speech_started_at = now
                    utterance.extend(pre_roll)
                    pre_roll.clear()
                    caption_pub.publish('Listening...')
                utterance.append(data)
                last_voice_at = now
            elif speech_started_at is None:
                pre_roll.append(data)
            else:
                utterance.append(data)

            if speech_started_at is None:
                continue
            if (now - last_voice_at < silence_seconds and
                    now - speech_started_at < max_utterance_seconds):
                continue

            audio = np.frombuffer(b''.join(utterance), dtype=np.int16)
            audio = audio.astype(np.float32) / 32768.0
            segments, _ = model.transcribe(
                audio,
                language='en',
                beam_size=5,
                initial_prompt=('PackGuard order verification. Products include '
                                'bottles, cups, apples, bananas, and oranges.'),
                condition_on_previous_text=False,
                vad_filter=True,
                vad_parameters={'min_silence_duration_ms': 500},
            )
            text = ' '.join(segment.text.strip() for segment in segments).strip()
            utterance.clear()
            pre_roll.clear()
            speech_started_at = last_voice_at = None
            if not text:
                continue

            rospy.loginfo('Recognized: %s', text)
            caption_pub.publish(text)
            intent, _ = parse_command(text)
            if intent == 'invalid':
                rospy.logwarn('Ignoring speech that is not a PackGuard command')
                continue
            command_pub.publish(text)


if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
