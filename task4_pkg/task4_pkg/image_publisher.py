#!/usr/bin/env python3
import cv2 as cv
import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from task4_interfaces.msg import BBoxArray

class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')

        self.pub = self.create_publisher(
            Image, 
            '/image_raw', 
            10
        )

        self.boxes = []
        self.create_subscription(
            BBoxArray, 
            '/raw_detection', 
            self.on_boxes, 
            10
        )

        self.bridge = CvBridge()
        self.cam = cv.VideoCapture(0)

        if not self.cam.isOpened():
            self.get_logger().error('Cannot open webcam')

        self.timer = self.create_timer(1/30, self.feed)
        
        self.get_logger().info('Image publisher node started')

    def feed(self):
        ok, frame = self.cam.read()

        if not ok:
            self.get_logger().error(
                'Cannot read frame from webcam', throttle_duration_sec=2.0)
            return

        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera'
        self.pub.publish(msg)

        for b in self.boxes:
            x, y, w, h = int(b.x), int(b.y), int(b.w), int(b.h)
            cv.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        cv.imshow('image_publisher', frame)

        if cv.waitKey(1) == 27:  # ESC key
            self.get_logger().info('Exiting Image Publisher node')
            rclpy.shutdown()

    def on_boxes(self, msg):
        self.boxes = msg.boxes


def main():
    rclpy.init()
    node = ImagePublisher()

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.cam.release()
        cv.destroyAllWindows()
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()