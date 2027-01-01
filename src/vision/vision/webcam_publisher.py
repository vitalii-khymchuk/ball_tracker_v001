#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import subprocess

class WebcamPublisher(Node):
    def __init__(self):
        super().__init__("webcam_publisher")

        self.publisher_ = self.create_publisher(Image, "camera/image_raw", 10)

        
        self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
        if not self.cap.isOpened():
            self.get_logger().error("Could not open /dev/video0")
            raise RuntimeError("Could not open camera")

        # Force YUYV 640x480 before requesting FPS
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"YUYV"))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        # Apply manual camera controls AFTER opening so the driver keeps them
        subprocess.run(
            [
                "v4l2-ctl", "-d", "/dev/video0",
                "-c", "power_line_frequency=1",
                "-c", "auto_exposure=1",        #1 manual
                "-c", "exposure_time_absolute=400",  # >300 brighter but slower fps
                "-c", "gain=8",     #8 is max. 0-8
            ],
            check=True,
        )


        self.br = CvBridge()

        timer_period = 1.0 / 25.0  #seconds = 25 hz
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        ret, frame = self.cap.read() #returns bull and Mat obj

        if not ret:
            self.get_logger().warning("Captured empty frame, skipping.")
            return  #skip this func if not retrived
    
        msg = self.br.cv2_to_imgmsg(frame, encoding="bgr8") #cv to ros2 img

        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = "camera_frame"

        self.publisher_.publish(msg)



def main(args=None):
    rclpy.init(args=args)
    webcam_publisher = WebcamPublisher()

    try:
        rclpy.spin(webcam_publisher)
    except KeyboardInterrupt:
        pass
    finally:
        webcam_publisher.cap.release()
        webcam_publisher.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()