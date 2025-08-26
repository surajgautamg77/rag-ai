import spacy
import os
import json
import random
import numpy as np
from spacy.training import Example
from spacy.lookups import Lookups

# Directories
MODEL_DIR = "./app/spacy_nlu_bot/models"
DATA_DIR = "./app/spacy_nlu_bot/data"
RESPONSE_DIR = "./app/spacy_nlu_bot/responses"

# Ensure directories exist
for directory in [MODEL_DIR, DATA_DIR, RESPONSE_DIR]:
    os.makedirs(directory, exist_ok=True)

class BotService:
    @staticmethod
    def softmax(x):
        e_x = np.exp(x - np.max(x))
        return e_x / e_x.sum()

    def process_bot_data(self):
        """Return general bot information."""
        available_bots = []
        if os.path.exists(DATA_DIR):
            for file in os.listdir(DATA_DIR):
                if file.endswith(".json"):
                    bot_id = file.split(".")[0]
                    available_bots.append(bot_id)
        
        return {
            "message": "Bot data processed",
            "available_bots": available_bots,
            "status": "operational"
        }

    def process_message(self, bot_id: str, text: str):
        """Load model and predict intent for the given text."""
        bot_model_path = os.path.join(MODEL_DIR, bot_id)
        print("bot_model_path:", bot_model_path)

        if not os.path.exists(bot_model_path):
            return {"error": f"Model not trained for bot '{bot_id}'."}

        try:
            nlp = spacy.load(bot_model_path)
        except Exception as e:
            return {"error": f"Failed to load model: {str(e)}"}

        try:
            doc = nlp(text)
            intent_scores = doc.cats

            if not intent_scores:
                return {"error": "No intent recognized", "response": "I'm not sure what you mean."}

            print(f"\n=== CONFIDENCE SCORES FOR INPUT: '{text}' ===")
            sorted_intents = sorted(intent_scores.items(), key=lambda x: x[1], reverse=True)
            for intent, score in sorted_intents:
                print(f"{intent:20} : {score:.4f} ({score*100:.2f}%)")
            print("=" * 50)

            max_intent = max(intent_scores, key=intent_scores.get)
            max_score = intent_scores[max_intent]

            return {
                "intent": max_intent if max_score > 0.85 else None,
                "intent_score": max_score,
                "all_scores": intent_scores
            }
        except Exception as e:
            return {"error": f"Error during prediction: {str(e)}", "response": "Something went wrong."}

    def get_response(self, bot_id: str, intent: str):
        """Load bot-specific responses from JSON file."""
        response_file = os.path.join(RESPONSE_DIR, f"{bot_id}.json")
        if not os.path.exists(response_file):
            return f"No response file found for {bot_id}."

        try:
            with open(response_file, "r", encoding="utf-8") as file:
                responses = json.load(file)
                return responses.get(intent, "I didn't understand that.")
        except json.JSONDecodeError:
            return "Response file is corrupted. Please check the JSON format."
        except Exception as e:
            return f"Error reading response file: {str(e)}"

    def train_bot(self, bot_id, training_data):
        """Train a text classification model for the bot."""
        if not training_data:
            return {"error": f"No training data found for bot '{bot_id}'."}

        try:
            nlp = spacy.load("en_core_web_sm")
        except Exception as e:
            return {"error": f"Failed to load spaCy model: {str(e)}"}

        # Optional lookups if needed
        lookups = Lookups()
        lookups.add_table("lexeme_norm", {"colour": "color", "organise": "organize"})
        nlp.vocab.lookups = lookups

        # Add textcat
        if "textcat" not in nlp.pipe_names:
            textcat = nlp.add_pipe("textcat", last=True)
        else:
            textcat = nlp.get_pipe("textcat")
        textcat.multilabel = False

        labels = list(training_data.keys())
        for label in labels:
            textcat.add_label(label)

        train_data = []
        for intent, phrases in training_data.items():
            for phrase in phrases:
                cats = {lbl: 0.0 for lbl in labels}
                cats[intent] = 1.0
                train_data.append((phrase.strip(), {"cats": cats}))

        if not train_data:
            return {"error": "No valid training examples found"}

        examples = [Example.from_dict(nlp.make_doc(text), ann) for text, ann in train_data]

        try:
            nlp.initialize(lambda: examples)
        except Exception as e:
            return {"error": f"Initialization failed: {str(e)}"}

        epochs = 10
        for epoch in range(epochs):
            random.shuffle(train_data)
            batches = [train_data[i:i + 8] for i in range(0, len(train_data), 8)]
            batch_losses = {}
            for batch in batches:
                batch_examples = [Example.from_dict(nlp.make_doc(text), ann) for text, ann in batch]
                nlp.update(batch_examples, drop=0.3, losses=batch_losses)
            print(f"Epoch {epoch + 1} Loss: {batch_losses}")

        bot_model_path = os.path.join(MODEL_DIR, bot_id)
        os.makedirs(bot_model_path, exist_ok=True)

        try:
            nlp.to_disk(bot_model_path)
            return {
                "message": f"Model trained successfully for bot '{bot_id}'",
                "epochs": epochs,
                "training_examples": len(train_data),
                "intents": labels
            }
        except Exception as e:
            return {"error": f"Error saving model: {str(e)}"}
