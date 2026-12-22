#!/usr/bin/env python3
"""AI Algorithm 2: Whisper speech recognition. Press Enter to talk, or type a command."""
import rospy
import sounddevice
import whisper
from std_msgs.msg import String

RATE = 16000
rospy.init_node('speech_recognition_node')
model = whisper.load_model(rospy.get_param('~model', 'base.en'))
seconds = rospy.get_param('~seconds', 4)
publisher = rospy.Publisher('/packguard/voice_command', String, queue_size=5)

while not rospy.is_shutdown():
    try:
        text = input('\nPress Enter and speak (or type a command): ').strip()
    except EOFError:
        break
    if not text:
        print('Listening...')
        audio = sounddevice.rec(int(seconds * RATE), samplerate=RATE,
                                channels=1, dtype='float32')
        sounddevice.wait()
        text = model.transcribe(audio.flatten(), language='en', fp16=False)['text'].strip()
        print('Heard: %s' % text)
    publisher.publish(text)
