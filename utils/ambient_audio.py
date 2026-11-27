import math
import os
import subprocess
import sys
import tempfile
import threading
import wave


class AmbientAudio:
    """Small cross-platform ambient lo-fi audio player using generated WAV files."""

    def __init__(self):
        self.process = None
        self.thread = None
        self.stop_event = threading.Event()

    def _wav_path(self, preset):
        cache_dir = os.path.join(tempfile.gettempdir(), "cozy-todo-ambient")
        os.makedirs(cache_dir, exist_ok=True)
        path = os.path.join(cache_dir, f"{preset}.wav")
        if os.path.exists(path):
            return path

        sample_rate = 22050
        seconds = 24
        frame_count = sample_rate * seconds
        rng_seed = sum(ord(char) for char in preset)

        presets = {
            "rainy": (174.61, 196.00, 220.00),
            "coffee": (196.00, 246.94, 293.66),
            "forest": (130.81, 164.81, 196.00),
            "ocean": (146.83, 174.61, 220.00),
            "jazz": (220.00, 261.63, 329.63),
            "white": (185.00, 220.00, 277.18),
        }
        frequencies = presets.get(preset, presets["jazz"])

        with wave.open(path, "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)

            frame_bytes = bytearray()
            noise = 0
            seed = rng_seed
            for i in range(frame_count):
                t = i / sample_rate
                # Gentle seeded noise, low-pass filtered for rain-like texture.
                seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
                white = (seed / 0x7FFFFFFF) * 2 - 1
                noise = noise * 0.92 + white * 0.08

                beat = int(t / 6) % len(frequencies)
                root = frequencies[beat]
                chord = (
                    math.sin(2 * math.pi * root * t) * 0.18
                    + math.sin(2 * math.pi * root * 1.25 * t) * 0.10
                    + math.sin(2 * math.pi * root * 1.5 * t) * 0.08
                )
                wobble = 0.75 + 0.25 * math.sin(2 * math.pi * 0.08 * t)
                sample = (chord * wobble + noise * 0.12) * 0.55

                value = max(-32767, min(32767, int(sample * 32767)))
                frame_bytes.extend(value.to_bytes(2, "little", signed=True))

            output.writeframes(bytes(frame_bytes))
        return path

    def play(self, preset):
        self.stop()
        self.stop_event.clear()

        def loop():
            path = self._wav_path(preset)
            if sys.platform == "darwin":
                while not self.stop_event.is_set():
                    process = subprocess.Popen(["afplay", "-v", "0.35", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.process = process
                    process.wait()
                    if self.process is process:
                        self.process = None
            elif sys.platform.startswith("linux"):
                while not self.stop_event.is_set():
                    process = subprocess.Popen(["aplay", "-q", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.process = process
                    process.wait()
                    if self.process is process:
                        self.process = None

        self.thread = threading.Thread(target=loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        process = self.process
        self.process = None
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                process.kill()
