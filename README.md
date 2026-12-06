# CST8504 Assignment 3 — ROS 2 Hearing

Target: Ubuntu 22.04, ROS 2 Humble. Copy both package folders into the existing Assignment 2 repository, not directly into a new nested workspace. Existing aisd_msgs must provide Speak.srv with `string words`, `---`, `string response`. Replace Student and student@example.com in both setup.py and package.xml files with your details.

## Install and build
```bash
source /opt/ros/humble/setup.bash
sudo apt update
sudo apt install python-is-python3 python3-pip alsa-utils ffmpeg python3-pyaudio portaudio19-dev
python3 -m pip install --user git+https://github.com/openai/whisper.git pydub gtts
cd ~/ros2_ws
rosdep install -i --from-path src --rosdistro humble -y
colcon build
source install/local_setup.bash
mkdir -p install/aisd_hearing/share/aisd_hearing/recordings
ros2 interface show aisd_msgs/srv/Speak
```
Use system Python 3.10, not the MediaPipe virtual environment, unless dependencies and ROS imports are verified there.

## Run standard mode
In each of four terminals source `/opt/ros/humble/setup.bash` and `~/ros2_ws/install/local_setup.bash`.
1. `ros2 run aisd_speaking speak`
2. `ros2 run aisd_hearing speak_client`
3. `ros2 run aisd_hearing words_publisher` (wait for Whisper ready; first run downloads model)
4. `ros2 run aisd_hearing recording_publisher`
Speak a short sentence, then wait about two seconds. Use headphones or keep speaker volume low to avoid the microphone recording the robot's reply. gTTS requires internet access.

## Tests
```bash
ros2 node list
ros2 topic list
ros2 topic echo /recording
# In another terminal:
ros2 topic echo /words
ros2 service type /speak
ros2 service call /speak aisd_msgs/srv/Speak "{words: 'Hello, this is a test'}"
ros2 topic pub --once /words std_msgs/msg/String "{data: 'Hello robot'}"
```
To list microphones: `ros2 run aisd_hearing recording_publisher -1`. To select a microphone, append its index instead of -1. If 16 kHz is unsupported, check device settings; the supplied audio helper supports resampling but the node defaults to 16 kHz.

## Optional bonus
Install Ollama using https://ollama.com/download/linux. Run `ollama serve` if the service is not already running. Run `ollama pull qwen2.5:0.5b`, then `ollama run qwen2.5:0.5b` to test. Stop the interactive model session with `/bye`.
Stop the standard speak_client with Ctrl+C and restart it with:
```bash
ros2 run aisd_hearing speak_client --ros-args -p input_topic:=answer
```
In a fifth sourced terminal run:
```bash
ros2 run aisd_hearing ollama_node --ros-args -p model:=qwen2.5:0.5b
```
Keep the other three nodes running. Ask a question and observe `ros2 topic echo /answer`. The Ollama node skips incoming messages while a generation is pending. The speaking client skips messages while playback is pending. Do not run both speaking clients simultaneously.

## Git submission
From the existing Assignment 2 repository, add the two packages and commit/push. The assignment requests intermediate commits for skeletons, recording, words, speaking and final build. If starting from scratch, stage the skeleton files first, then each implementation separately. Do not commit build/install/log folders, recordings or model weights. Verify the GitHub repository contains both packages.

## Verification status
Python syntax checked only; ROS runtime, microphone, model downloads, network, playback and actual Git submission require the loaner laptop. No demonstration results are claimed.
