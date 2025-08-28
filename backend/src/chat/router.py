from fastapi import APIRouter, UploadFile, File, HTTPException
from agent_tools.transcribe import transcribe_audio_file
from agent_tools.agent import process_query

router = APIRouter()

@router.post("/message")
async def process_audio(audio: UploadFile = File(...)):
    try:
        # Transcribe audio to text
        transcribed_text = await transcribe_audio_file(audio)
        print(f"Transcribed text: {transcribed_text}")

        # Process with the agent
        response = await process_query(transcribed_text)
        print(f"Response: {response}")

        return {"message": response}
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error processing audio: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
