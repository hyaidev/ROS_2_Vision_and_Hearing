# ROS 2 Vision and Hearing

**CST8504 – Applying AI Techniques | Assignments 2 and 3**

## Project Overview

This project integrates computer vision, robot motion control, speech recognition, speech synthesis and generative AI using ROS 2 Humble. Assignment 2 provides MediaPipe hand gesture recognition and motion control. Assignment 3 extends the system with microphone input, Whisper speech recognition and spoken responses. An optional Ollama voice assistant generates answers using a local language model.

## Demo Video
https://youtu.be/fxwxrD9fG1s

## Features

- Hand gesture recognition and robot motion control (Assignment 2).
- Microphone recording, silence detection, normalization, trimming and padding.
- Speech recognition using the Whisper base model and 16 kHz WAV files.
- Text-to-speech using gTTS, Pydub and FFmpeg.
- Asynchronous ROS 2 service requests and configurable input topics.
- Optional Ollama integration with background processing and configurable model selection.

## Architecture

```mermaid
flowchart TD
    A[Microphone] --> B[Recording Publisher]
    B -->|/recording| C[Words Publisher - Whisper]
    C -->|/words - echo mode| D[Speak Client]
    C -->|/words - AI mode| E[Ollama Node]
    E -->|/answer| D
    D -->|/speak service| F[Speak Service - gTTS]
    F --> G[Speaker]
```

## ROS 2 Packages

| Package | Responsibility |
| --- | --- |
| `aisd_msgs` | Custom messages and service interfaces |
| `aisd_vision` | Hand gesture recognition |
| `aisd_motion` | Robot motion control |
| `aisd_hearing` | Audio recording, speech recognition, speak client and Ollama integration |
| `aisd_speaking` | Speech synthesis and audio playback |

## Assignment 3 Implementation

- **`recording_publisher.py`** captures microphone input with PyAudio, processes audio and publishes the completed WAV file path. Six audio helpers adapted from the supplied `unr_deepspeech` source are `is_silent`, `normalize`, `trim`, `add_silence`, `record` and `record_to_file`.
- **`words_publisher.py`** subscribes to `/recording`, transcribes English speech with Whisper and publishes nonempty recognized text to `/words`.
- **`speak_client.py`** sends asynchronous service requests, using `/words` in echo mode or `/answer` in AI mode. New messages are skipped while a request is pending.
- **`speak.py`** generates English speech with gTTS, decodes the MP3 in memory using Pydub, plays it and returns `OK` or an error response.
- **`ollama_node.py`** sends recognized text to the local Ollama API using a background worker and publishes generated answers. The default model is `qwen2.5:0.5b`; additional utterances are skipped while a request is pending.

## Communication Interfaces

| Interface | Type | Purpose |
| --- | --- | --- |
| `/recording` | `std_msgs/msg/String` | WAV file path |
| `/words` | `std_msgs/msg/String` | Recognized speech |
| `/answer` | `std_msgs/msg/String` | AI-generated answer |
| `/speak` | `aisd_msgs/srv/Speak` | Speech request and response |

```text
string words
---
string response
```

## Installation

Target environment: Ubuntu 22.04, ROS 2 Humble and Python 3.10. A microphone, speaker and internet access for gTTS are required. The following uses a separate workspace to avoid duplicate packages in an existing workspace.

```bash
mkdir -p ~/ros2_ws_a3/src
cd ~/ros2_ws_a3/src
git clone https://github.com/hyaidev/ROS_2_Vision_and_Hearing.git
sudo apt update
sudo apt install python-is-python3 python3-pip alsa-utils ffmpeg python3-pyaudio portaudio19-dev
python3 -m pip install --user git+https://github.com/openai/whisper.git
python3 -m pip install --user pydub gtts
source /opt/ros/humble/setup.bash
cd ~/ros2_ws_a3
rosdep install -i --from-path src --rosdistro humble -y
colcon build
source install/local_setup.bash
mkdir -p ~/ros2_ws_a3/install/aisd_hearing/share/aisd_hearing/recordings
```

The existing vision packages may require their Assignment 2 dependencies, including MediaPipe. Private repositories require authorized GitHub access.

## Running the System

Open four terminals and source the environment in each:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws_a3/install/local_setup.bash
```

Run one command per terminal, in order:

```bash
ros2 run aisd_speaking speak
ros2 run aisd_hearing speak_client
ros2 run aisd_hearing words_publisher
ros2 run aisd_hearing recording_publisher
```

Wait for Whisper to load before speaking. To list microphone devices or select a device (example index 2):

```bash
ros2 run aisd_hearing recording_publisher -1
ros2 run aisd_hearing recording_publisher 2
```

## Optional Bonus: Ollama Voice Assistant

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:0.5b
```

Start `ollama serve` if the server is not already running. Keep the recording publisher, words publisher and speaking service running. Stop the standard speak client and restart it with:

```bash
ros2 run aisd_hearing speak_client --ros-args -p input_topic:=answer
```

In another sourced terminal, run:

```bash
ros2 run aisd_hearing ollama_node --ros-args -p model:=qwen2.5:0.5b
```

## Testing and Demonstration

```bash
ros2 node list
ros2 topic list
ros2 topic echo /recording
ros2 topic echo /words
ros2 topic echo /answer
ros2 service list
ros2 service call /speak aisd_msgs/srv/Speak "{words: 'Hello, this is a ROS 2 test'}"
```

Run the topic echo commands separately; `/answer` is used in AI mode only.

| Mode | Example input | Expected output |
| --- | --- | --- |
| Echo | Hello, how are you? | I heard: Hello, how are you? |
| AI assistant | What is the capital of Canada? | The capital of Canada is Ottawa. |

These are expected demonstration outcomes, not recorded test results. Hardware and end-to-end ROS 2 testing remain to be verified.

## Implementation Improvements

The implementation extends the provided templates with asynchronous service requests, automatic recording directory creation, consecutive silence counting, configurable client input topics, error handling and background Ollama processing.

## Limitations and Future Work

Recognition depends on microphone quality and background noise. gTTS requires internet access, and Whisper and Ollama consume memory and processing resources. Speaker feedback can trigger additional recordings, and WAV files accumulate over time. Future work includes wake-word detection, recording cleanup, multilingual support and offline speech synthesis.

## Conclusion

This project demonstrates a modular ROS 2 approach to integrating vision, motion control, hearing, speaking and generative AI for interactive robotics.

## Acknowledgements

CST8504 course materials and provided templates; ROS 2, MediaPipe, OpenAI Whisper, PyAudio, gTTS, Pydub, FFmpeg and Ollama. The original `unr_deepspeech_LICENSE` is retained in `aisd_hearing` for the adapted audio-processing functions.
