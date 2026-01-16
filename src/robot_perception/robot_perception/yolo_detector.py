#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
from ultralytics import YOLO

class YoloDetector(Node):

    def __init__(self):
        super().__init__('yolo_detector')
        
        self.bridge = CvBridge()
        self.model = YOLO('yolov8n.pt') 
        self.get_logger().info('YOLOv8 Ready!')

        # Subscriber (Camera)
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10)

        # Publisher 1: The Image with boxes (For Human/RViz)
        self.image_pub = self.create_publisher(Image, '/perception/detection_image', 10)
        
        # Publisher 2: The Object Names (For Robot Logic)
        self.text_pub = self.create_publisher(String, '/perception/detected_objects', 10)

    def image_callback(self, msg):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            results = self.model(cv_image, verbose=False)
            
            # 1. Detect Objects and Create List
            detected_names = []
            for r in results:
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    name = self.model.names[cls_id]
                    detected_names.append(name)

            # 2. Publish the list of names (e.g., "person, chair, laptop")
            if detected_names:
                msg_str = String()
                msg_str.data = ",".join(detected_names)
                self.text_pub.publish(msg_str)
                # self.get_logger().info(f'Detected: {msg_str.data}')

            # 3. Draw and Publish Image
            annotated_frame = results[0].plot(line_width=3, font_size=2.0)
            out_msg = self.bridge.cv2_to_imgmsg(annotated_frame, encoding='bgr8')
            self.image_pub.publish(out_msg)

        except Exception as e:
            self.get_logger().error(f'Error: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = YoloDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()