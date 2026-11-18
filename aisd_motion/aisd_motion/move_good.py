
import rclpy
from rclpy.node import Node
from aisd_msgs.msg import Hand
from geometry_msgs.msg import Twist


class Move(Node):
    def __init__(self):
        super().__init__('move')

        # Subscribe to finger coordinates from the Hands node.
        self.subscription = self.create_subscription(
            Hand, 'cmd_hand', self.listener_callback, 10
        )

        # Publish movement commands to the robot or simulator.
        self.vel_publisher = self.create_publisher(
            Twist, 'cmd_vel', 10
        )

    def listener_callback(self, msg):
        # Initialize angular and linear velocities.
        angle = 0.0
        linear = 0.0

        # Use the index finger's X position to turn.
        if msg.xindex > 0.55:
            self.get_logger().info('right')
            angle = -0.1
        elif msg.xindex < 0.45:
            self.get_logger().info('left')
            angle = 0.1
        else:
            angle = 0.0

        # Compare index and pinky positions to move forward.
        if msg.xindex > msg.xpinky:
            self.get_logger().info('come')
            linear = 0.5
        else:
            self.get_logger().info('stay')
            linear = 0.0

        # Create a Twist message containing movement commands.
        twist = Twist()
        twist.linear.x = linear
        twist.angular.z = angle

        # Publish only when a subscriber is connected.
        self.vel_publisher.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = Move()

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

