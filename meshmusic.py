#!/usr/bin/env python3
"""
Meshtastic MQTT Sound Notifier

Subscribes to an MQTT server that sends Meshtastic packets.
When a packet arrives, determines the node ID that performed the packet uplink
and generates 4 short sounds based on the last four hex digits of the node ID.

Implelmented by Jim Schrempp 2025 with a healthy dose of Co-pilot assistance.

"""

import json
import logging
import random
import asyncio
import signal
import aiomqtt
from synthwave import Synthwave
from config import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC, MQTT_USERNAME, MQTT_PASSWORD

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize sound synthesizer
synth = Synthwave()

# Function not used at this time
def extract_node_id(packet_data):
    """
    Extract the node ID from a Meshtastic packet.
    
    Args:
        packet_data (dict): The parsed packet data from MQTT
        
    Returns:
        str or None: The node ID as a hex string, or None if not found
    """
    try:
        # Meshtastic packets typically contain 'from' field with node ID
        if isinstance(packet_data, dict):
            if 'from' in packet_data:
                return packet_data['from']
            elif 'fromId' in packet_data:
                return packet_data['fromId']
        return None
    except Exception as e:
        logger.error(f"Error extracting node ID: {e}")
        logger.debug(f"Packet data: {packet_data}")
        return None

# function not used at this time
def get_last_four_hex_digits(node_id):
    """
    Extract the last four hex digits from a node ID.
    
    Args:
        node_id (str or int): The node ID
        
    Returns:
        str: The last four hex digits as a string
    """
    try:
        # Convert to int if string
        if isinstance(node_id, str):
            # Handle both hex strings and decimal strings
            if node_id.startswith('0x') or node_id.startswith('0X'):
                node_int = int(node_id, 16)
            else:
                node_int = int(node_id)
        else:
            node_int = int(node_id)
        
        # Get last 16 bits (4 hex digits) using bitmask
        last_four = node_int & 0xFFFF
        return f"{last_four:04x}"
    except (ValueError, TypeError) as e:
        logger.error(f"Error converting node ID to hex: {e}")
        return "0000"


def generate_sound_from_hex(hex_digits):
    """
    Generate a short sound based on the last four hex digits of the node ID.
    
    Each hex digit maps to a frequency, creating a unique tone for each node.
    
    Args:
        hex_digits (str): Four hex digits (0-F for each digit)
    """
    try:
        logger.debug(f"Generating sound for hex digits: {hex_digits}")
        
        # Convert each hex digit to a frequency
        frequencies = []
        for hex_char in hex_digits:
            # Map hex digit (0-F) to frequency range (200-2000 Hz)
            hex_val = int(hex_char, 16)  # 0-15
            freq = 200 + (hex_val * (2000 - 200) / 15)
            frequencies.append(freq)
            logger.debug(f"Hex {hex_char} -> {freq:.1f} Hz")
        
        # Play the tones sequentially
        duration_per_tone = 0.2  # 200ms per tone
        
        for freq in frequencies:
            synth.play_tone(frequency=freq, duration=duration_per_tone)
            logger.debug(f"Played tone at {freq:.1f} Hz")
        
        logger.debug("Sound generation complete")
        
    except Exception as e:
        logger.error(f"Error generating sound: {e}")


def play_startup_test():
    """
    Play four random test tones on startup to verify audio is working.
    """
    try:
        logger.info("Playing startup audio test...")
        duration_per_tone = 0.3  # 300ms per tone

        logger.info("Test tones")
        synth.play_tone(1922, duration=duration_per_tone)
        synth.play_tone(233, duration=duration_per_tone)
        synth.play_tone(800, duration=duration_per_tone)
        synth.play_tone(3000, duration=duration_per_tone)
        
        logger.info("Startup audio test complete - audio is working!")
        
    except Exception as e:
        logger.error(f"Error during startup audio test: {e}")


async def process_message(payload, Node=None):
    """
    Process an incoming MQTT message.
    
    Args:
        payload (bytes): The raw message payload (not used at this time)
        Node (str or None): The node ID extracted from the topic slug
    """
    try:
        # Parse the JSON payload
        #packet_data = json.loads(payload.decode('utf-8'))

        # Allow Node (topic slug) to be passed in; prefer node ID from payload if present
        #node_id = extract_node_id(packet_data) or Node

        node_id =  Node # prefer topic slug for now
        if node_id is not None:
            #logger.info(f"Packet uplink from node ID: {node_id}")

            # Get last four hex digits
            #hex_digits = get_last_four_hex_digits(Node)

            #get last four characters of node
            hex_digits = Node[-4:]

            logger.info(f"Last four hex digits: {hex_digits}")

            # Generate sound based on hex digits off the event loop so we don't block
            try:
                # Python 3.9+: use asyncio.to_thread for running blocking IO in a thread
                asyncio.create_task(asyncio.to_thread(generate_sound_from_hex, hex_digits))
            except AttributeError:
                # Fallback for older Python versions
                loop = asyncio.get_running_loop()
                loop.run_in_executor(None, generate_sound_from_hex, hex_digits)
        else:
            logger.warning("Could not extract node ID from packet or topic")
            
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON payload: {e}")
    except Exception as e:
        logger.error(f"Error processing message: {e}")


async def main():
    """
    Main async function to start the MQTT client and listen for Meshtastic packets.
    """
    logger.info("Starting Meshtastic MeshMusic")
    logger.info("Firt implementation by Jim Schrempp 2025")
    
    # Play startup audio test
    play_startup_test()
    
    logger.info(f"Connecting to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}")
    
    try:
        # Event used to signal shutdown from signal handlers
        stop_event = asyncio.Event()

        def _handle_exit():
            logger.info("Exit signal received — scheduling shutdown")
            stop_event.set()

        loop = asyncio.get_running_loop()
        # Register signal handlers for graceful shutdown
        try:
            loop.add_signal_handler(signal.SIGINT, _handle_exit)
            loop.add_signal_handler(signal.SIGTERM, _handle_exit)
        except NotImplementedError:
            # add_signal_handler may not be implemented on some platforms (e.g., Windows)
            pass

        async with aiomqtt.Client(
            hostname=MQTT_BROKER,
            port=MQTT_PORT,
            username=MQTT_USERNAME,
            password=MQTT_PASSWORD,
        ) as client:
            logger.info("Connected to MQTT broker successfully")
            logger.info(f"Subscribing to topic: {MQTT_TOPIC}")
            
            await client.subscribe(MQTT_TOPIC)
            
            logger.info("Starting MQTT message loop...")

            async def _consume_messages():
                try:
                    async for message in client.messages:
                        if stop_event.is_set():
                            break

                        # The slug of the message topic is the Node ID of the MQTT uplink
                        logger.info(f"Received message on topic {message.topic}")
                        strTopic = str(message.topic)

                        # Parse topic into Node (prefer second-to-last when last is 'decoded')
                        parts = strTopic.split('/')
                        node_slug = parts[-1] if parts else ''
                        if node_slug.lower() == 'decoded' and len(parts) > 1:
                            Node = parts[-2]
                        else:
                            Node = node_slug

                        logger.info(f"Node (topic slug): {Node}")

                        # Log payload safely (decode bytes)
                        # try:
                        #     payload_text = message.payload.decode('utf-8')
                        # except Exception:
                        #     payload_text = message.payload.decode('utf-8', errors='replace')
                        # #logger.info(f"Payload: {payload_text}")

                        # Pass Node into the message processor; audio will be scheduled from there
                        await process_message(message.payload, Node=Node)
                except asyncio.CancelledError:
                    logger.info("Message consumer cancelled")

            consumer_task = asyncio.create_task(_consume_messages())

            # Wait for stop event (triggered by signal) or consumer task finishing
            await stop_event.wait()

            # Shutdown: cancel consumer and wait for it to finish
            consumer_task.cancel()
            try:
                await consumer_task
            except asyncio.CancelledError:
                pass
                    
    except aiomqtt.MqttError as e:
        logger.error(f"MQTT error: {e}")
    except ConnectionRefusedError:
        logger.error(f"Could not connect to MQTT broker at {MQTT_BROKER}:{MQTT_PORT}")
        logger.error("Ensure the MQTT broker is running and accessible")
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt, shutting down...")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
