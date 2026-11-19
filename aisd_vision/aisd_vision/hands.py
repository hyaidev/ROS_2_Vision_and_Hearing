
import cv2
import mediapipe as mp
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
from aisd_msgs.msg import Hand


class Hands(Node):

    def __init__(self):
        super().__init__('hands')

        self.bridge = CvBridge()

        self.publisher_ = self.create_publisher(
            Hand, 'cmd_hand', 10
        )

        self.subscription = self.create_subscription(
            Image,
            'video_frames',
            self.image_callback,
            10
        )

        self.mp_hands = mp.solutions.hands
        self.detector = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        self.get_logger().info('Hand detection started')

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(
            msg, desired_encoding='bgr8'
        )

        rgb_frame = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )

        results = self.detector.process(rgb_frame)

        if results.multi_hand_landmarks:
            landmarks = results.multi_hand_landmarks[0].landmark

            index_tip = landmarks[
                self.mp_hands.HandLandmark.INDEX_FINGER_TIP
            ]

            pinky_tip = landmarks[
                self.mp_hands.HandLandmark.PINKY_TIP
            ]

            thumb_tip = landmarks[
                self.mp_hands.HandLandmark.THUMB_TIP
            ]

            hand_msg = Hand()
            hand_msg.xindex = float(index_tip.x)
            hand_msg.xpinky = float(pinky_tip.x)
            hand_msg.xthumb = float(thumb_tip.x)
            
            self.publisher_.publish(hand_msg)

    def destroy_node(self):
        self.detector.close()
        return super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = Hands()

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
