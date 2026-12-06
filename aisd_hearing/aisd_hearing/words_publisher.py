import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import whisper

class WordsPublisher(Node):
    def __init__(self):
        super().__init__('words_publisher')
        self.publisher_ = self.create_publisher(String, 'words', 10)
        self.model = whisper.load_model('base')
        self.subscription = self.create_subscription(String, 'recording', self.listener_callback, 10)
        self.get_logger().info('Whisper ready')

    def listener_callback(self, msg):
        # Whisper loads and decodes the WAV file directly.
        try:
            text = self.mystt(msg.data)
            if text:
                self.get_logger().info('I heard: ' + text)
                self.publisher_.publish(String(data=text))
        except Exception as exc:
            self.get_logger().error(str(exc))

    def mystt(self, audio):
        return self.model.transcribe(audio, fp16=False, language='en')['text'].strip()

def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = WordsPublisher()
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
