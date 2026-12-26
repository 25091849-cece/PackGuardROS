# PackGuardROS
WOA7018 Autonomous Robotics: order packing verification on the Jupiter Robot.

- **AI Algorithm 1:** YOLOv8 Object Detection (pre-trained `yolov8n.pt`)
- **AI Algorithm 2:** Faster-Whisper Speech Recognition (`base.en`)

## Install (Ubuntu, ROS Noetic, Python 3.8+)
    cd ~/mustar/catkin_ws/src
    git clone https://github.com/25091849-cece/PackGuardROS.git
    sudo apt install espeak libportaudio2
    python3 -m pip install -r PackGuardROS/requirements.txt
    cd ~/catkin_ws && catkin_make && source devel/setup.bash

YOLO and Faster-Whisper download their model weights on first run, so the first
launch needs internet access.

## Run
Terminal 1:

    roslaunch PackGuardROS packguard.launch # to use laptop camera
    roslaunch PackGuardROS packguard.launch device:=2 # to use robot camera

This opens the camera view with live YOLO annotations and speech captions below the
image. On a headless system, disable the viewer with `show_image_view:=false`; the
annotated stream remains available on `/packguard/debug_image`.

Terminal 2 (microphone; Faster-Whisper listens continuously):

    rosrun PackGuardROS speech_recognition_node.py

The view captions recognized speech and PackGuard's spoken replies. Say: "add two
bottles and one apple" -> "confirm" -> place items -> "check" -> fix -> "check again".
An order sentence replaces the previous order. Unrecognized transcripts are captioned
but ignored. To select a microphone, pass its PortAudio device index with
`_audio_device:=N`. For a smaller model, pass `_model_size:=tiny.en`; the default is
`base.en`.

Other camera: `roslaunch PackGuardROS packguard.launch device:=1`.
Camera already published by the robot's driver:
`roslaunch PackGuardROS packguard.launch use_camera_node:=false image_topic:=/camera/rgb/image_raw`

## Demo and evidence
    rqt_graph
Results are logged to `~/packguard_log.csv`.

## Test
    python3 -m unittest discover -s test

## Limitations
Category-level recognition of five products, visible items only, local CSV storage, manual handling.
