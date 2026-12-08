
import subprocess
import tempfile
from pathlib import Path

from faster_whisper import WhisperModel


# Load the model only once.
_model = None


def get_whisper_model():
    global _model

    if _model is None:
        print("[INFO] Loading Whisper tiny model...")
        _model = WhisperModel(
            "tiny",
            device="cpu",
            compute_type="int8"
        )

    return _model


def format_timestamp(seconds):
    minutes = int(seconds // 60)
    remaining = seconds % 60

    return f"{minutes:02d}:{remaining:05.2f}"


def extract_video(file_path):
    results = []

    try:
        path = Path(file_path)

        if not path.exists() or path.stat().st_size == 0:
            return results

        with tempfile.TemporaryDirectory() as temp_dir:
            audio_path = Path(temp_dir) / "audio.wav"

            # convert video to 16kHz mono wav for whisper
            command = [
                "ffmpeg",
                "-y",
                "-i", str(path),
                "-vn",
                "-ac", "1",
                "-ar", "16000",
                "-c:a", "pcm_s16le",
                str(audio_path)
            ]

            process = subprocess.run(
                command,
                capture_output=True,
                text=True
            )

            if process.returncode != 0:
                print(f"[VIDEO ERROR] Audio extraction failed: {path.name}")
                return results

            if not audio_path.exists() or audio_path.stat().st_size == 0:
                print(f"[VIDEO WARNING] No audio found: {path.name}")
                return results

            model = get_whisper_model()

            segments, info = model.transcribe(
                str(audio_path),
                beam_size=1,
                vad_filter=True
            )

            for segment in segments:
                text = segment.text.strip()

                if not text:
                    continue

                results.append({
                    "text": text,
                    "source_file": path.name,
                    "file_type": "mp4",
                    "page_number": None,
                    "timestamp": {
                        "start": segment.start,
                        "end": segment.end,
                        "formatted": (
                            f"{format_timestamp(segment.start)} - "
                            f"{format_timestamp(segment.end)}"
                        )
                    }
                })

            print(
                f"[VIDEO SUCCESS] {path.name}: "
                f"{len(results)} speech segments"
            )

    except FileNotFoundError:
        print("[VIDEO ERROR] FFmpeg is not installed or not in PATH.")

    except Exception as error:
        print(f"[VIDEO ERROR] {file_path}: {error}")

    return results
