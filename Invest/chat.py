import random
import json
import torch
import os
import logging
from pathlib import Path

from .model import NeuralNet
from .nltk_utils import bag_of_words, tokenize

logger = logging.getLogger(__name__)

# Get the base directory for file paths
BASE_DIR = Path(__file__).resolve().parent


class ChatBot:
    """
    Chatbot class with singleton pattern for efficient model loading
    Loads model once and reuses it (not on every request!)
    """
    _instance = None
    _model = None
    _intents = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ChatBot, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize the model once"""
        try:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
            logger.info(f"Using device: {self.device}")
            
            # Load intents
            intents_path = BASE_DIR / 'intents.json'
            with open(intents_path, 'r') as f:
                self._intents = json.load(f)
            
            # Load model
            model_path = BASE_DIR / 'data.pth'
            data = torch.load(model_path, map_location=self.device)
            
            input_size = data["input_size"]
            hidden_size = data["hidden_size"]
            output_size = data["output_size"]
            self.all_words = data['all_words']
            self.tags = data['tags']
            model_state = data["model_state"]
            
            # Create and load model
            self._model = NeuralNet(input_size, hidden_size, output_size).to(self.device)
            self._model.load_state_dict(model_state)
            self._model.eval()
            
            logger.info("ChatBot model loaded successfully")
        except Exception as e:
            logger.error(f"Error initializing ChatBot: {str(e)}")
            raise
    
    def get_response(self, message):
        """
        Get response from the chatbot
        Much faster since model is already loaded!
        """
        try:
            if not message or not isinstance(message, str):
                return "Please provide a valid message"
            
            # Preprocess input
            sentence = tokenize(message.lower())
            X = bag_of_words(sentence, self.all_words)
            X = X.reshape(1, X.shape[0])
            X = torch.from_numpy(X).to(self.device)
            
            # Get prediction
            with torch.no_grad():
                output = self._model(X)
            
            _, predicted = torch.max(output, dim=1)
            tag = self.tags[predicted.item()]
            
            # Get confidence score
            probs = torch.softmax(output, dim=1)
            prob = probs[0][predicted.item()].item()
            
            # Only respond if confident
            confidence_threshold = 0.75
            if prob > confidence_threshold:
                for intent in self._intents['intents']:
                    if tag == intent["tag"]:
                        response = random.choice(intent['responses'])
                        logger.info(f"Bot response: {response} (confidence: {prob:.2f})")
                        return response
            
            logger.warning(f"Low confidence response (confidence: {prob:.2f})")
            return "I don't understand that. Could you rephrase?"
        
        except Exception as e:
            logger.error(f"Error getting response: {str(e)}")
            return "Sorry, I encountered an error. Please try again."


# Create singleton instance
_chatbot = ChatBot()


def bot_answer(message):
    """
    Main function called from views
    Returns bot response for given message
    """
    return _chatbot.get_response(message)