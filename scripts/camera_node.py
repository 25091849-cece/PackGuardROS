#!/usr/bin/env python3
"""Publishes webcam frames on /camera/image_raw."""
import cv2
import rospy
from sensor_msgs.msg import Image
from packguard.images import to_msg

rospy.init_node('camera_node')
device = rospy.get_param('~device', 0)
camera = cv2.VideoCapture(device)
if not camera.isOpened():
    raise SystemExit('Cannot open camera %s' % device)
publisher = rospy.Publisher('/camera/image_raw', Image, queue_size=1)
rate = rospy.Rate(10)
while not rospy.is_shutdown():
    ok, frame = camera.read()
    if ok:
        publisher.publish(to_msg(frame, rospy.Time.now()))
    else:
        rospy.logwarn_throttle(5, 'No frame from camera')
    rate.sleep()
camera.release()
