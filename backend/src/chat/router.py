from fastapi import APIRouter, UploadFile, File, HTTPException
from .service import transcribe_audio_file

router = APIRouter()


@router.post("/message")
async def process_audio(audio: UploadFile = File(...)):
    try:
        text = await transcribe_audio_file(audio)
        print(text)  # Print the transcribed text to the terminal
        return {"message": text}
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error processing audio: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


