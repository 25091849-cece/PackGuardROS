#!/usr/bin/env python3
"""Continuously publish YOLOv8 detections and verify orders on request."""
import json
import threading
import rospy
from sensor_msgs.msg import Image
from std_msgs.msg import String
from ultralytics import YOLO
from packguard.captions import append_captions
from packguard.images import to_bgr, to_msg
from packguard.logic import count_labels

rospy.init_node('object_detection_node')
model = YOLO(rospy.get_param('~model', 'yolov8n.pt'))
confidence = rospy.get_param('~confidence', 0.4)
latest = None
pending_request = None
voice_caption = ''
response_caption = ''
state_lock = threading.Lock()


def on_image(msg):
    global latest
    with state_lock:
        latest = msg


def on_voice_caption(msg):
    global voice_caption
    with state_lock:
        voice_caption = msg.data


def on_response(msg):
    global response_caption
    with state_lock:
        response_caption = msg.data


def on_control(msg):
    """Input: JSON {action, id}. Output: JSON {id, counts} or {id, error}."""
    global pending_request
    request = json.loads(msg.data)
    with state_lock:
        if request['action'] == 'verify':
            pending_request = {'id': request['id'], 'after': rospy.Time.now()}
        else:
            pending_request = None


def detect(msg):
    frame = to_bgr(msg)
    if frame.mean() < 30:
        raise ValueError('image is too dark')
    found = model(frame, conf=confidence, verbose=False)[0]
    return found, count_labels(model.names[int(c)] for c in found.boxes.cls)


detections = rospy.Publisher('/packguard/detections', String, queue_size=5)
debug = rospy.Publisher('/packguard/debug_image', Image, queue_size=1, latch=True)
rospy.Subscriber(rospy.get_param('~image_topic', '/camera/image_raw'), Image, on_image,
                 queue_size=1, buff_size=2 ** 24)
rospy.Subscriber('/packguard/voice_caption', String, on_voice_caption)
rospy.Subscriber('/packguard/response', String, on_response)
rospy.Subscriber('/packguard/control', String, on_control)
rospy.loginfo('YOLOv8 ready; publishing live detections')

rate = rospy.Rate(rospy.get_param('~detection_rate', 5))
last_processed_stamp = None
while not rospy.is_shutdown():
    with state_lock:
        msg = latest
        request = pending_request
        current_voice_caption = voice_caption
        current_response_caption = response_caption
    if msg is not None and msg.header.stamp != last_processed_stamp:
        result = {'id': request['id']} if request else None
        try:
            found, counts = detect(msg)
            frame = append_captions(found.plot(), current_voice_caption,
                                    current_response_caption)
            debug.publish(to_msg(frame, msg.header.stamp))
            if result is not None and msg.header.stamp > request['after']:
                result['counts'] = counts
        except Exception as error:
            rospy.logerr('Detection failed: %s', error)
            frame = append_captions(to_bgr(msg), current_voice_caption,
                                    current_response_caption)
            debug.publish(to_msg(frame, msg.header.stamp))
            if result is not None and msg.header.stamp > request['after']:
                result['error'] = str(error)

        last_processed_stamp = msg.header.stamp
        if result is not None and msg.header.stamp > request['after']:
            with state_lock:
                if pending_request is request:
                    pending_request = None
                    detections.publish(json.dumps(result))
    rate.sleep()
