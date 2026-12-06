from std_msgs.msg import String
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

class SpeakClient(Node):
    def __init__(self):
        super().__init__('speak_client')
        self.declare_parameter('input_topic', 'words')
        topic = self.get_parameter('input_topic').value
        self.cli = self.create_client(Speak, 'speak')
        self.subscription = self.create_subscription(String, topic, self.listener_callback, 10)
        self.pending = None
        self.echo = topic == 'words'

    def listener_callback(self, msg):
        # Do not block the executor waiting for the service response.
        if self.pending is not None and not self.pending.done():
            self.get_logger().warning('Speaker busy; skipping new message')
            return
        if not self.cli.service_is_ready():
            self.get_logger().warning('Speak service unavailable')
            return
        request = Speak.Request()
        request.words = 'I heard: ' + msg.data if self.echo else msg.data
        self.pending = self.cli.call_async(request)
        self.pending.add_done_callback(self.on_response)

    def on_response(self, future):
        try:
            self.get_logger().info('Speak response: ' + future.result().response)
        except Exception as exc:
            self.get_logger().error(str(exc))

def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = SpeakClient()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
