#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class WebcamPublisher(Node):
    def __init__(self):
        super().__init__("webcam_publisher")

        self.publisher_ = self.create_publisher(Image, "camera/image_raw", 10)

        self.cap = cv2.VideoCapture(0)  #obj connected to webcam
        if not self.cap.isOpened():
            self.get_logger().error("Failed to open webcam.")

        self.br = CvBridge()

        timer_period = 0.033  #seconds = 30 hz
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
        rclpy.shutdown()

if __name__ == "__main__":
    main()