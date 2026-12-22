#!/usr/bin/env python3
"""Speaks every message on /packguard/response."""
import queue
import pyttsx3
import rospy
from std_msgs.msg import String

rospy.init_node('speech_response_node')
messages = queue.Queue()
engine = pyttsx3.init()
engine.setProperty('rate', 150)
rospy.Subscriber('/packguard/response', String, lambda m: messages.put(m.data))
while not rospy.is_shutdown():
    try:
        text = messages.get(timeout=0.2)
    except queue.Empty:
        continue
    rospy.loginfo('PackGuard: %s', text)
    engine.say(text)
    engine.runAndWait()
