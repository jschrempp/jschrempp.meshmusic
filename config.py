"""
Configuration settings for Meshtastic Sound Notifier
"""

# MQTT Broker settings
MQTT_BROKER = "mqtt.bayme.sh"  # Change to your MQTT broker address
MQTT_PORT = 1883           # Standard MQTT port
MQTT_TOPIC = "msh/US/bayarea/2/e/MediumFast/#"  # Meshtastic topic for decoded packets

# MQTT Authentication
MQTT_USERNAME = "meshdev"  # MQTT broker username
MQTT_PASSWORD = "large4cats"  # MQTT broker password

# Sound settings
SOUND_ENABLED = True
MIN_FREQUENCY = 200   # Hz
MAX_FREQUENCY = 2000  # Hz
TONE_DURATION = 0.2   # seconds
