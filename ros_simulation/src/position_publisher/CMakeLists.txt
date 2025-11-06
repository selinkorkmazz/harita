cmake_minimum_required(VERSION 3.0.2)
project(position_publisher)

find_package(catkin REQUIRED COMPONENTS
  rospy
  geometry_msgs
)

catkin_package()

include_directories(
  ${catkin_INCLUDE_DIRS}
)

# Python betiğini install dizinine kopyalamak için
install(PROGRAMS src/publisher_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)