"""sensor_msgs/Image <-> OpenCV without cv_bridge (which is awkward with Python 3 on Melodic)."""
import numpy as np
from sensor_msgs.msg import Image


def to_msg(frame, stamp):
    msg = Image(height=frame.shape[0], width=frame.shape[1], encoding='bgr8',
                step=frame.shape[1] * 3, data=frame.tobytes())
    msg.header.stamp = stamp
    return msg


def to_bgr(msg):
    if msg.encoding not in ('bgr8', 'rgb8'):
        raise ValueError('Unsupported encoding: ' + msg.encoding)
    rows = np.frombuffer(msg.data, np.uint8).reshape(msg.height, msg.step)
    frame = rows[:, :msg.width * 3].reshape(msg.height, msg.width, 3)
    return frame[:, :, ::-1].copy() if msg.encoding == 'rgb8' else frame.copy()
