#!/usr/bin/env python3
"""Optional: appends each verification result to a CSV file."""
import csv
import json
import os
from datetime import datetime
import rospy
from std_msgs.msg import String

rospy.init_node('logging_node')
path = os.path.expanduser(rospy.get_param('~path', '~/packguard_log.csv'))
FIELDS = ['approved', 'expected', 'detected', 'missing', 'excess']


def on_status(msg):
    data = json.loads(msg.data)
    new = not os.path.exists(path)
    with open(path, 'a') as handle:
        writer = csv.writer(handle)
        if new:
            writer.writerow(['time'] + FIELDS)
        writer.writerow([datetime.now().isoformat()] + [json.dumps(data[f]) for f in FIELDS])


rospy.Subscriber('/packguard/status', String, on_status)
rospy.spin()
