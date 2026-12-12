#!/usr/bin/env python3
import cv2 as cv
import os
import rclpy
from ament_index_python.packages import get_package_share_directory
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from task4_interfaces.msg import BBox, BBoxArray

class DetectionNode(Node):
    def __init__(self):
        super().__init__('detection_node')

        self.bridge = CvBridge()

        # Load the face detector
        cascade_path = os.path.join(
            get_package_share_directory('task4_pkg'),
            'haarcascade',
            'haarcascade_frontalface_default.xml'
        )

        self.face_cascade = cv.CascadeClassifier(cascade_path)

        if self.face_cascade.empty():
            self.get_logger().error('Failed to load Haar Cascade')
            raise RuntimeError('Cascade classifier is empty')

        self.get_logger().info('Haar Cascade loaded successfully')

        self.sub = self.create_subscription(
            Image,
            '/image_raw',
            self.detection,
            1
        )

        self.pub_img = self.create_publisher(
            Image,
            '/image_with_detection',
            10
        )

        self.pub_boxes = self.create_publisher(
            BBoxArray,
            '/raw_detection',
            10
        )

        self.get_logger().info('Detection node started')

    def detection(self, msg):
        # Convert ROS Image to OpenCV image
        frame = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding='bgr8'
        )

        # Convert to grayscale
        gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)

        # Face detection
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        detection_msg = BBoxArray()

        for (x, y, w, h) in faces:
            cv.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            box = BBox()

            box.x = float(x)
            box.y = float(y)
            box.w = float(w)
            box.h = float(h)

            detection_msg.boxes.append(box)

        self.pub_boxes.publish(detection_msg)

        # Convert OpenCV image to ROS Image
        output_msg = self.bridge.cv2_to_imgmsg(
            frame,
            encoding='bgr8'
        )

        # Preserve original timestamp and frame ID
        output_msg.header = msg.header

        # Publish annotated image
        self.pub_img.publish(output_msg)


def main():
    rclpy.init()
    node = DetectionNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()