from app.spacy_nlu_bot.services import BotService
from app.spacy_nlu_bot.models.request_models import ChatRequest

bot_service = BotService()

def get_bot_data():
    """
    Optional helper to retrieve generic bot data.
    """
    return bot_service.process_bot_data()

def handle_chat(bot_id: str, request: ChatRequest):
    """
    Handles a chat request by forwarding the message to the service layer.
    """
    try:
        return bot_service.process_message(bot_id, request.message)
    except Exception as e:
        return {"error": f"Error processing message: {str(e)}"}

def handle_train(bot_id: str, training_data):
    """
    Handles training for a specific bot.
    """
    try:
        return bot_service.train_bot(bot_id, training_data)
    except Exception as e:
        return {"error": f"Error during training: {str(e)}"}