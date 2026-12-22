#!/usr/bin/env python3
"""Turns recognised text into a confirmed order and triggers verification."""
import json
import rospy
from std_msgs.msg import String
from packguard.logic import parse_command, describe

pending, confirmed, request_id = None, None, 0


def on_command(msg):
    """Input: recognised text. Outputs: order, control and spoken response topics."""
    global pending, confirmed, request_id
    intent, items = parse_command(msg.data)
    if intent == 'order':
        pending, confirmed = items, None
        control.publish(json.dumps({'action': 'cancel'}))
        say('You ordered %s. Say confirm or cancel.' % describe(items))
    elif intent == 'confirm' and pending:
        confirmed, pending = pending, None
        order.publish(json.dumps(confirmed))
        say('Order confirmed. Place the items, then say check.')
    elif intent == 'check' and confirmed:
        request_id += 1
        control.publish(json.dumps({'action': 'verify', 'id': request_id}))
    elif intent == 'cancel':
        pending = confirmed = None
        control.publish(json.dumps({'action': 'cancel'}))
        say('Order cancelled.')
    elif intent in ('confirm', 'check'):
        say('There is no order to %s.' % intent)
    else:
        say('Sorry, please repeat. For example, add two bottles and one apple.')


rospy.init_node('order_management_node')
order = rospy.Publisher('/packguard/order', String, queue_size=5, latch=True)
control = rospy.Publisher('/packguard/control', String, queue_size=5)
response = rospy.Publisher('/packguard/response', String, queue_size=5)
say = response.publish
rospy.Subscriber('/packguard/voice_command', String, on_command)
rospy.spin()
