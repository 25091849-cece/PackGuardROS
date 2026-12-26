#!/usr/bin/env python3
"""Speaks every message on /packguard/response."""
import queue
import time
import pyttsx3
import rospy
from std_msgs.msg import Bool, String

rospy.init_node('speech_response_node')
messages = queue.Queue()
engine = pyttsx3.init()
engine.setProperty('rate', 150)
speech_state = rospy.Publisher('/packguard/tts_active', Bool, queue_size=1, latch=True)
speech_state.publish(False)
rospy.Subscriber('/packguard/response', String, lambda m: messages.put(m.data))
while not rospy.is_shutdown():
    try:
        text = messages.get(timeout=0.2)
    except queue.Empty:
        continue
    rospy.loginfo('PackGuard: %s', text)
    speech_state.publish(True)
    try:
        time.sleep(0.1)
        engine.say(text)
        engine.runAndWait()
        time.sleep(0.4)
    finally:
        speech_state.publish(False)
