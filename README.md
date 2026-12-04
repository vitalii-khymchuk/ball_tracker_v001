How to develop inside of docker container?

Install docker
Install "Remote development" extension for vs code
If u r linux user run "xhost +local:docker" in terminal to allow container to broadcast graphical apps (for rviz, gazebo)
When u opened this repo in vs code, click to left bottom corner
Click reopen in container
SELECT CONTAINER MATCHING UR OPERATING SYSTEM!
When container will run, use vscode embeded terminal to operate ros2

After u launched cointainer, build the project and source termanal with commands below:
colcon build --symlink-install
source /install/setup.bash

Good luck



Package installation
If u install package by terminal with command like "sudo apt-get install ros-jazzy-cool-package", it will be lost after container restart.
Please add those packages to Dockerfile (both in root and .devconainer folders). Ask AI or me how to do it.

Custom messages and services types
Use src/custom_intefaces/msg to add new message type
Use src/custom_intefaces/srv to add new service type
Don't forget to register it in CMakeLists.txt

Demo run
After docker container setup, run:
ros2 launch ball_tracker_launch bot.launch.py 
(it will run basic publisher-subscriber example)