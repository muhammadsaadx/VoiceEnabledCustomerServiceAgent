import whisper
import tempfile
import os
from pydub import AudioSegment
from fastapi import HTTPException

# Load Whisper model once
try:
    model = whisper.load_model("base")
except Exception as e:
    print(f"Failed to load Whisper model: {e}")
    raise Exception("Whisper model initialization failed")


async def transcribe_audio_file(audio_file) -> str:
    # Validate file type
    if audio_file.content_type is None or not audio_file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="Invalid or missing file type. Please upload an audio file.")

    # Save audio to a temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_file:
        temp_file.write(await audio_file.read())
        temp_path = temp_file.name

    try:
        # Convert .webm to .wav using pydub
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as wav_file:
            wav_path = wav_file.name
            audio_segment = AudioSegment.from_file(temp_path, format="webm")
            audio_segment.export(wav_path, format="wav")

        try:
            # Transcribe .wav using Whisper
            result = model.transcribe(wav_path)
            text = result.get("text", "")
            if not isinstance(text, str):
                raise HTTPException(status_code=500, detail=f"Unexpected transcription result type: {type(text)}")
            text = text.strip()
            if not text:
                raise HTTPException(status_code=400, detail="No text detected in audio.")
            return text
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")
        finally:
            # Clean up .wav file
            try:
                os.unlink(wav_path)
            except Exception as e:
                print(f"Failed to delete temporary WAV file: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio conversion failed: {str(e)}")
    finally:
        # Clean up .webm file
        try:
            os.unlink(temp_path)
        except Exception as e:
            print(f"Failed to delete temporary WEBM file: {e}")
