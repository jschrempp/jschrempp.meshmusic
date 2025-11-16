# Meshtastic Vocalizer

A Python program that subscribes to an MQTT server receiving Meshtastic packets and generates unique sounds based on node IDs.

## Author

Jim Schrempp in an hour with a healthy dose of Co-Pilot. Nov 2025.

## Features

- **Async MQTT Client**: Uses `aiomqtt` for non-blocking MQTT communication
- **MQTT Subscription**: Listens to Meshtastic MQTT messages for packet uplinks
- **Node ID Detection**: Extracts the source node ID from incoming packets
- **Sound Generation**: Creates unique tones based on the last four hex digits of the node ID
- **Logging**: Comprehensive logging for debugging and monitoring
- **Startup Audio Test**: Plays 4 random tones on startup to verify audio is working

## Requirements

- Python 3.7+

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd jschrempp.meshsounds
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### macOS Specific Notes

**Installing PyAudio on macOS:**

If you encounter issues installing PyAudio, you may need to install PortAudio first:

```bash
# Using Homebrew
brew install portaudio

# Then install PyAudio
pip install PyAudio
```

Alternatively, if the above doesn't work:

```bash
pip install pyaudio --global-option='build_ext' --global-option='-I/usr/local/include' --global-option='-L/usr/local/lib'
```

## Configuration

Edit `config.py` to set your MQTT broker details:

```python
MQTT_BROKER = "192.168.1.100"  # Your MQTT broker address
MQTT_PORT = 1883               # MQTT port (default: 1883)
MQTT_TOPIC = "msh/+/decoded"   # Topic for Meshtastic decoded packets
```

## Usage

Run the program:

```bash
python3 meshmusic.py
```

The program will:
1. Connect to the configured MQTT broker
2. Subscribe to Meshtastic packet topics
3. Listen for incoming packets
4. Generate sounds based on node IDs that send packets

### Example Output

```
2025-11-16 10:30:45,123 - __main__ - INFO - Starting Meshtastic Sound Notifier
2025-11-16 10:30:45,125 - __main__ - INFO - Connecting to MQTT broker at localhost:1883
2025-11-16 10:30:45,126 - __main__ - INFO - Starting MQTT network loop...
2025-11-16 10:30:45,250 - __main__ - INFO - Connected to MQTT broker successfully
2025-11-16 10:30:45,251 - __main__ - INFO - Subscribing to topic: msh/+/decoded
2025-11-16 10:30:52,456 - __main__ - INFO - Received message on topic msh/1/decoded
2025-11-16 10:30:52,457 - __main__ - INFO - Packet uplink from node ID: 1234567890
2025-11-16 10:30:52,458 - __main__ - INFO - Last four hex digits: abcd
2025-11-16 10:30:52,459 - __main__ - INFO - Generating sound for hex digits: abcd
```

## Testing

mosquitto_pub -h mqtt.bayme.sh -t 'msh/abcd1234/decoded' -m '{"from":"0x1234abcd","decoded":{}}'

The program should log Node abcd1234 (or the proper slug), compute the last 4 hex digits, and play the corresponding tones without blocking the MQTT loop.

## How It Works

### Sound Generation Algorithm

Each node ID is converted to the last four hexadecimal digits. Each hex digit (0-F) is mapped to a frequency range (200-2000 Hz):

- `0` → 200 Hz
- `1` → 306 Hz
- `2` → 413 Hz
- ...
- `F` → 2000 Hz

For example, node ID ending in `0xABCD` generates four sequential tones at the corresponding frequencies.

### Packet Structure

At this time the program does NOT parse the packets, instead using the nodeId of the MQTT uploader.

The program expects Meshtastic MQTT packets in JSON format with a `from` or `fromId` field:

```json
{
  "from": "1234567890",
  "to": "9876543210",
  "decoded": {
    "portnum": "TEXT_MESSAGE_APP",
    "payload": "..."
  }
}
```

## Architecture

The application uses **aiomqtt**, an async MQTT client built on asyncio, which provides:

- **Non-blocking I/O**: All network operations are async, allowing efficient resource usage
- **Clean API**: Context managers for automatic connection management
- **Message streaming**: Async iterators for seamless message handling

### Key Components

1. **MQTT Client**: Connects to broker with credentials and subscribes to `MQTT_TOPIC`
2. **Message Loop**: Continuously receives and processes incoming messages
3. **Packet Processor**: Extracts node IDs and converts to hex digits
4. **Sound Generator**: Generates unique tones based on node ID patterns

## Troubleshooting

### MQTT Connection Issues

- Verify your MQTT broker is running: `telnet <broker-ip> 1883`
- Check broker credentials if required
- Ensure firewall allows port 1883

### Audio Issues (macOS)

- Make sure no other application is blocking audio output
- Check system volume is not muted
- Try reinstalling PyAudio with Homebrew's PortAudio

### No Packets Received

- Verify Meshtastic gateway is publishing to MQTT
- Check MQTT topic matches `MQTT_TOPIC` in `config.py`
- Enable debug logging by setting `logging.basicConfig(level=logging.DEBUG)`

## Logging

The program uses Python's logging module. To enable debug logging, modify the logging level:

```python
# In meshtastic_sound_notifier.py
logging.basicConfig(level=logging.DEBUG)
```

## Project Structure

```
jschrempp.meshsounds/
├── meshmusic.py  # Main application
├── config.py                     # Configuration settings
├── synthwave.py                  # Audio synthesis module
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## License

CC BY-NC-SA 4.0   https://creativecommons.org/licenses/by-nc-sa/4.0/

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.
