from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from app.spacy_nlu_bot import controllers
from app.spacy_nlu_bot.models.request_models import ChatRequest
import json
import uuid
import os

router = APIRouter()

@router.post("/{bot_id}/chat")
async def chat(bot_id: str, request: ChatRequest):
    """
    Endpoint to process a chat message and return the predicted intent and response.
    """
    return controllers.handle_chat(bot_id, request)

@router.post("/{bot_id}/train")
async def train_model(bot_id: str, file: UploadFile = File(...)):
    """
    Upload a training JSON file, validate it, and trigger training.
    """
    try:
        content = await file.read()
        data = json.loads(content)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON format")

    # Validate format
    if not isinstance(data, dict):
        raise HTTPException(status_code=422, detail="JSON must be an object/dict")
    for key, value in data.items():
        if not isinstance(key, str) or not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            raise HTTPException(
                status_code=422,
                detail="Each key must be a string and each value must be a list of strings"
            )

    # Generate unique ID (still useful for tracking/logging)
    unique_id = str(uuid.uuid4())

    # Call the controller with data
    result = controllers.handle_train(bot_id, training_data=data)

    return JSONResponse(content={
        "message": "Training started successfully",
        "bot_id": bot_id,
        "uuid": unique_id,
        "result": result
    })

    
    # return controllers.handle_train(bot_id, training_data=data)

@router.get("/")
async def get_bot_info():
    """
    Endpoint to retrieve general bot information.
    """
    return controllers.get_bot_data()