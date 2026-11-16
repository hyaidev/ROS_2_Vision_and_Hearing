
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class ImagePublisher(Node):

    def __init__(self):
        super().__init__('image_publisher')

        # Publish ROS 2 Image messages to the video_frames topic
        self.publisher_ = self.create_publisher(
            Image, 'video_frames', 10
        )

        # Capture an image every 0.1 seconds
        self.timer = self.create_timer(
            0.1, self.timer_callback
        )

        # Open the default webcam
        self.cap = cv2.VideoCapture(0)

        # Convert OpenCV images into ROS 2 Image messages
        self.br = CvBridge()

        if not self.cap.isOpened():
            self.get_logger().error('Cannot open camera')

    def timer_callback(self):
        # Read one frame from the camera
        ret, frame = self.cap.read()

        # Publish the frame if capture was successful
        if ret:
            image_msg = self.br.cv2_to_imgmsg(
                frame, encoding='bgr8'
            )
            self.publisher_.publish(image_msg)


def main(args=None):
    rclpy.init(args=args)

    image_publisher = ImagePublisher()

    try:
        rclpy.spin(image_publisher)
    except KeyboardInterrupt:
        pass
    finally:
        image_publisher.cap.release()
        image_publisher.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
