# Audio helpers adapted from unr_deepspeech; see unr_deepspeech_LICENSE.
from ament_index_python.packages import get_package_share_directory
from sys import byteorder
from array import array
from struct import pack
import sys
import os
import wave
import audioop
import pyaudio
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

THRESHOLD = 500
CHUNK_SIZE = 1024
FORMAT = pyaudio.paInt16

class RecordingPublisher(Node):
    def __init__(self):
        super().__init__('recording_publisher')
        self.publisher_ = self.create_publisher(String, 'recording', 10)
        self.device = find_device(rclpy.utilities.remove_ros_args(sys.argv))
        self.audio_path = os.path.join(get_package_share_directory('aisd_hearing'), 'recordings')
        os.makedirs(self.audio_path, exist_ok=True)
        self.timer = self.create_timer(1.0, self.listen)

    def listen(self):
        # Record one utterance, then publish its completed WAV file path.
        path = os.path.join(self.audio_path, str(self.get_clock().now().nanoseconds) + '.wav')
        self.get_logger().info('Ready to record')
        record_to_file(path, 16000, self.device)
        self.publisher_.publish(String(data=path))
        self.get_logger().info('Published: ' + path)

def is_silent(snd_data):
    "Returns 'True' if below the 'silent' threshold"
    return max(abs(i) for i in snd_data) < THRESHOLD

def normalize(snd_data):
    "Average the volume out"
    MAXIMUM = 16384
    times = float(MAXIMUM)/max(abs(i) for i in snd_data)

    r = array('h')
    for i in snd_data:
        r.append(int(i*times))
    return r

def trim(snd_data):
    "Trim the blank spots at the start and end"
    def _trim(snd_data):
        snd_started = False
        r = array('h')

        for i in snd_data:
            if not snd_started and abs(i)>THRESHOLD:
                snd_started = True
                r.append(i)

            elif snd_started:
                r.append(i)
        return r

    # Trim to the left
    snd_data = _trim(snd_data)

    # Trim to the right
    snd_data.reverse()
    snd_data = _trim(snd_data)
    snd_data.reverse()
    return snd_data

def add_silence(snd_data, seconds, rate):
    "Add silence to the start and end of 'snd_data' of length 'seconds' (float)"
    r = array('h', [0 for i in range(int(seconds*rate))])
    r.extend(snd_data)
    r.extend([0 for i in range(int(seconds*rate))])
    return r

def record(rate, device):
    """
    Record a word or words from the microphone and
    return the data as an array of signed shorts.

    Normalizes the audio, trims silence from the
    start and end, and pads with 0.5 seconds of
    blank sound to make sure VLC et al can play
    it without getting chopped off.
    """
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=1, rate=rate,
        input=True, output=False, frames_per_buffer=CHUNK_SIZE,
        input_device_index=device)

    num_silent = 0
    snd_started = False

    r = array('h')

    try:
        while rclpy.ok():
            # little endian, signed short
            snd_data = array('h', stream.read(CHUNK_SIZE, exception_on_overflow=False))
            if byteorder == 'big':
                snd_data.byteswap()
            silent = is_silent(snd_data)
            if snd_started or not silent:
                r.extend(snd_data)

            if silent and snd_started:
                num_silent += 1
            elif not silent:
                snd_started = True
                num_silent = 0

            if snd_started and num_silent > 30:
                break

    finally:
        sample_width = p.get_sample_size(FORMAT)
        stream.stop_stream()
        stream.close()
        p.terminate()
    if not rclpy.ok():
        raise KeyboardInterrupt

    r = normalize(r)
    r = trim(r)
    r = add_silence(r, 0.5, rate)
    return sample_width, r

def record_to_file(path, rate, device):
    "Records from the microphone and outputs the resulting data to 'path'"
    sample_width, data = record(rate, device)

    if rate != 16000:
        data_16GHz = audioop.ratecv(data, sample_width, 1, rate, 16000, None)[0]
    else:
        data_16GHz = pack('<' + ('h'*len(data)), *data)
        
    wf = wave.open(path, 'wb')
    wf.setnchannels(1)
    wf.setsampwidth(sample_width)
    wf.setframerate(16000)
    wf.writeframes(data_16GHz)
    wf.close()

def find_device(args):
    p = pyaudio.PyAudio()
    try:
        devices = [p.get_device_info_by_index(i) for i in range(p.get_device_count())]
        inputs = [d for d in devices if d['maxInputChannels'] > 0]
        if len(args) > 1:
            index = int(args[1])
            if index == -1:
                for d in inputs:
                    print(d['index'], d['name'])
                raise SystemExit(0)
            if index not in [d['index'] for d in inputs]:
                raise ValueError('Invalid input device index')
            return index
        return int(p.get_default_input_device_info()['index'])
    finally:
        p.terminate()

def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = RecordingPublisher()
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
