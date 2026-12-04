cmake_minimum_required(VERSION 3.8)
project(ball_tracker_launch)

find_package(ament_cmake REQUIRED)

# install(DIRECTORY launch config (use config if u have launch counfig)
install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME})

ament_package()