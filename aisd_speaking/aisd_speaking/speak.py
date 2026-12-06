import io
from gtts import gTTS
from pydub import AudioSegment
from pydub.playback import play
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

class SpeakService(Node):
    def __init__(self):
        super().__init__('speak')
        self.service = self.create_service(Speak, 'speak', self.speak_callback)

    def speak_callback(self, request, response):
        try:
            # Keep the generated MP3 in memory instead of creating a disk file.
            with io.BytesIO() as f:
                # Send English text to gTTS and write the returned MP3.
                gTTS(text=request.words, lang='en').write_to_fp(f)
                # Rewind so the decoder starts at the beginning.
                f.seek(0)
                # Decode MP3 into an audio segment.
                song = AudioSegment.from_file(f, format='mp3')
                # Play the audio through the default speaker.
                play(song)
                # Acknowledge successful playback to the client.
                response.response = 'OK'
        except Exception as exc:
            self.get_logger().error(str(exc))
            response.response = 'ERROR: ' + str(exc)
        return response

def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = SpeakService()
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
