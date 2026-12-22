#!/usr/bin/env python3
"""Compares detected quantities with the confirmed order."""
import json
import rospy
from std_msgs.msg import String
from packguard.logic import verify

expected, waiting_for = None, None


def on_order(msg):
    global expected
    expected = json.loads(msg.data)


def on_control(msg):
    global expected, waiting_for
    request = json.loads(msg.data)
    if request['action'] == 'verify':
        waiting_for = request['id']
    else:
        expected, waiting_for = None, None


def on_detections(msg):
    """Input: JSON detections. Ignores stale or cancelled requests."""
    global waiting_for
    result = json.loads(msg.data)
    if not expected or result['id'] != waiting_for:
        return
    waiting_for = None
    if 'error' in result:
        response.publish('I cannot check the order. Please adjust the camera and try again.')
        return
    approved, missing, excess, message = verify(expected, result['counts'])
    response.publish(message)
    status.publish(json.dumps({'approved': approved, 'expected': expected,
                               'detected': result['counts'],
                               'missing': missing, 'excess': excess}))


rospy.init_node('verification_node')
response = rospy.Publisher('/packguard/response', String, queue_size=5)
status = rospy.Publisher('/packguard/status', String, queue_size=5)
rospy.Subscriber('/packguard/order', String, on_order)
rospy.Subscriber('/packguard/control', String, on_control)
rospy.Subscriber('/packguard/detections', String, on_detections)
rospy.spin()
