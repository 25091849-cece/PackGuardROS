cmake_minimum_required(VERSION 3.0.2)
project(PackGuardROS)
find_package(catkin REQUIRED COMPONENTS rospy std_msgs sensor_msgs)
catkin_python_setup()
catkin_package()
catkin_install_python(PROGRAMS
  scripts/camera_node.py scripts/detection_node.py scripts/speech_recognition_node.py
  scripts/order_management_node.py scripts/verification_node.py
  scripts/speech_response_node.py scripts/logging_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION})
install(DIRECTORY launch DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION})
