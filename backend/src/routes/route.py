from fastapi import APIRouter, UploadFile, File, HTTPException
import whisper
import tempfile
import os
from pydub import AudioSegment

router = APIRouter()

try:
    model = whisper.load_model("base")
except Exception as e:
    print(f"Failed to load Whisper model: {e}")
    raise Exception("Whisper model initialization failed")

@router.post("/message")
async def process_audio(audio: UploadFile = File(...)):
    try:
        # Validate file type
        if audio.content_type is None or not audio.content_type.startswith("audio/"):
            raise HTTPException(status_code=400, detail="Invalid or missing file type. Please upload an audio file.")

        # Save audio to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_file:
            temp_file.write(await audio.read())
            temp_path = temp_file.name

        try:
            # Convert .webm to .wav using pydub
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as wav_file:
                wav_path = wav_file.name
                audio_segment = AudioSegment.from_file(temp_path, format="webm")
                audio_segment.export(wav_path, format="wav")

            # Transcribe .wav using Whisper
            try:
                result = model.transcribe(wav_path)
                # Ensure result["text"] is a string
                text = result.get("text", "")
                if not isinstance(text, str):
                    raise HTTPException(status_code=500, detail=f"Unexpected transcription result type: {type(text)}")
                text = text.strip()
                if not text:
                    raise HTTPException(status_code=400, detail="No text detected in audio.")
                print(text)  # Print the transcribed text to the terminal
                return {"message": text}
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

    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error processing audio: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")