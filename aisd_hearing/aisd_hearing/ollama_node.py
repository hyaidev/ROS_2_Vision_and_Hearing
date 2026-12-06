import json
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class OllamaNode(Node):
    def __init__(self):
        super().__init__('ollama_node')
        self.declare_parameter('model', 'qwen2.5:0.5b')
        self.publisher_ = self.create_publisher(String, 'answer', 10)
        self.subscription = self.create_subscription(String, 'words', self.on_words, 10)
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.pending = None
        self.timer = self.create_timer(0.2, self.check_answer)

    def on_words(self, msg):
        # Drop new requests while one answer is pending to avoid a backlog.
        if self.pending is not None:
            self.get_logger().warning('Ollama busy; skipping utterance')
            return
        self.pending = self.pool.submit(self.ask, msg.data, self.get_parameter('model').value)

    @staticmethod
    def ask(text, model):
        payload = json.dumps({'model': model, 'prompt': 'Answer briefly in English: ' + text, 'stream': False}).encode()
        req = Request('http://127.0.0.1:11434/api/generate', data=payload, headers={'Content-Type': 'application/json'})
        with urlopen(req, timeout=60) as reply:
            return json.load(reply)['response'].strip()

    def check_answer(self):
        if self.pending is None or not self.pending.done():
            return
        try:
            answer = self.pending.result()
            if answer:
                self.publisher_.publish(String(data=answer))
                self.get_logger().info(answer)
        except Exception as exc:
            self.get_logger().error(str(exc))
        finally:
            self.pending = None

    def destroy_node(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        return super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = OllamaNode()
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
