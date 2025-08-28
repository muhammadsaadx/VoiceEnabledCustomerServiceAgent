from fastapi import APIRouter, UploadFile, File, HTTPException
from .service import transcribe_audio_file
from agent_tools.agent import process_query

router = APIRouter()

@router.post("/message")
async def process_audio(audio: UploadFile = File(...)):
    try:
        transcribed_text = await transcribe_audio_file(audio)
        print(f"Transcribed text: {transcribed_text}")
        #result = await process_query("I want to return order id #222. It's a clothing item but I've already worn it and I damaaged it.")
        result = await process_query(transcribed_text)
        print(f"Response: {result['response']}")
        return {
            "message": transcribed_text,
            "response": result["response"],
            "intent": result["intent"],
            "orderNumber": result["orderNumber"],
            "reason": result["reason"]
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error processing audio: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/text-message")
async def process_text(data: dict):
    try:
        query = data.get("message", "").strip()
        state = data.get("state", {})
        if not query:
            raise HTTPException(status_code=400, detail="No text provided")
        result = await process_query(query, state)
        print(f"Response: {result['response']}")
        return {
            "response": result["response"],
            "intent": result["intent"],
            "orderNumber": result["orderNumber"],
            "reason": result["reason"]
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error processing text: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")