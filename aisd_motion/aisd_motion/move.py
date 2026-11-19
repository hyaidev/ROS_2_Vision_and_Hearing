import time

import rclpy
from rclpy.node import Node
from aisd_msgs.msg import Hand
from geometry_msgs.msg import Twist


class Move(Node):
    def __init__(self):
        super().__init__('move')

        # Conservative initial speeds
        self.forward_speed = 0.05
        self.turn_speed = 0.05

        # Stop when hand messages are lost
        self.hand_timeout = 0.5
        self.last_hand_time = None

        # Subscribe to hand coordinates
        self.subscription = self.create_subscription(
            Hand,
            'cmd_hand',
            self.listener_callback,
            10
        )

        # Publish robot velocity commands
        self.vel_publisher = self.create_publisher(
            Twist,
            'cmd_vel',
            10
        )

        # Regularly check for lost hand tracking
        self.timer = self.create_timer(
            0.1,
            self.check_timeout
        )

        self.get_logger().info(
            'Gesture motion controller started'
        )

    def publish_velocity(self, linear, angular):
        twist = Twist()
        twist.linear.x = float(linear)
        twist.angular.z = float(angular)
        self.vel_publisher.publish(twist)

    def listener_callback(self, msg):
        self.last_hand_time = time.monotonic()

        index = msg.xindex
        pinky = msg.xpinky
        thumb = msg.xthumb

        linear = 0.0
        angular = 0.0

        # LEFT: index on left side
        if index < 0.40:
            angular = self.turn_speed
            command = 'LEFT'

        # RIGHT: index on right side
        elif index > 0.60:
            angular = -self.turn_speed
            command = 'RIGHT'

        # COME: index right of pinky
        elif index - pinky > 0.08:
            linear = self.forward_speed
            command = 'COME'

        # FAR: index left of pinky
        # elif pinky - index > 0.08:
        elif thumb - index > 0.08:
            linear = -self.forward_speed
            command = 'FAR'

        else:
            command = 'STOP'

        self.publish_velocity(linear, angular)
        self.get_logger().info(command)    

    def check_timeout(self):
        if self.last_hand_time is None:
            self.publish_velocity(0.0, 0.0)
            return

        elapsed = time.monotonic() - self.last_hand_time

        if elapsed > self.hand_timeout:
            self.publish_velocity(0.0, 0.0)

    def destroy_node(self):
        self.publish_velocity(0.0, 0.0)
        return super().destroy_node()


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