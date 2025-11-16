"""
Simple sound synthesis module using pyaudio and numpy.

Generates pure sine wave tones at specified frequencies.
"""

import numpy as np
import pyaudio
import logging

logger = logging.getLogger(__name__)


class Synthwave:
    """
    Simple audio synthesizer for generating tones.
    """
    
    def __init__(self, sample_rate=44100):
        """
        Initialize the synthesizer.
        
        Args:
            sample_rate (int): Audio sample rate in Hz (default: 44100)
        """
        self.sample_rate = sample_rate
        self.p = pyaudio.PyAudio()
        logger.debug(f"Initialized Synthwave with sample rate: {sample_rate}")
    
    def play_tone(self, frequency, duration, amplitude=0.3):
        """
        Play a pure sine wave tone.
        
        Args:
            frequency (float): Frequency of the tone in Hz
            duration (float): Duration of the tone in seconds
            amplitude (float): Amplitude (0.0 to 1.0), default 0.3
        """
        try:
            # Calculate number of samples
            num_samples = int(self.sample_rate * duration)
            
            # Generate time array
            t = np.linspace(0, duration, num_samples, False)
            
            # Generate sine wave
            wave = amplitude * np.sin(2 * np.pi * frequency * t)
            
            # Convert to 16-bit audio
            wave = np.int16(wave * 32767)
            
            # Open audio stream
            stream = self.p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                output=True
            )
            
            # Play the tone
            stream.write(wave.tobytes())
            stream.stop_stream()
            stream.close()
            
            logger.debug(f"Played {frequency:.1f} Hz tone for {duration}s")
            
        except Exception as e:
            logger.error(f"Error playing tone: {e}")
    
    def __del__(self):
        """Clean up audio resources."""
        try:
            self.p.terminate()
        except Exception as e:
            logger.error(f"Error terminating audio: {e}")
