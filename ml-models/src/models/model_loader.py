"""
Model initialization and loading utilities
"""
import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    CLIPProcessor,
    CLIPModel,
    AutoModel
)
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ModelLoader:
    """Centralized model loading and initialization"""
    
    def __init__(self, device="cpu"):
        self.device = device
        self.models = {}
        
    def load_text_model(self, model_name="microsoft/xlm-roberta-base"):
        """Load and quantize text classification model"""
        logger.info(f"Loading text model: {model_name}")
        
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSequenceClassification.from_pretrained(
            model_name,
            num_labels=2
        )
        
        # Quantize for faster inference
        model = torch.quantization.quantize_dynamic(
            model, {torch.nn.Linear}, dtype=torch.qint8
        )
        model.eval()
        
        self.models['text_tokenizer'] = tokenizer
        self.models['text_model'] = model
        
        logger.info("Text model loaded and quantized")
        return tokenizer, model
    
    def load_image_model(self, model_name="openai/clip-vit-base-patch32"):
        """Load and quantize image model"""
        logger.info(f"Loading image model: {model_name}")
        
        processor = CLIPProcessor.from_pretrained(model_name)
        model = CLIPModel.from_pretrained(model_name)
        
        # Quantize
        model = torch.quantization.quantize_dynamic(
            model, {torch.nn.Linear}, dtype=torch.qint8
        )
        model.eval()
        
        self.models['image_processor'] = processor
        self.models['image_model'] = model
        
        logger.info("Image model loaded and quantized")
        return processor, model
    
    def load_multimodal_model(self, model_name="facebook/flava-full"):
        """Load multimodal fusion model"""
        logger.info(f"Loading multimodal model: {model_name}")
        
        try:
            model = AutoModel.from_pretrained(model_name)
            model = torch.quantization.quantize_dynamic(
                model, {torch.nn.Linear}, dtype=torch.qint8
            )
            model.eval()
            
            self.models['multimodal_model'] = model
            logger.info("Multimodal model loaded")
            return model
        except Exception as e:
            logger.warning(f"Could not load multimodal model: {e}")
            return None
    
    def load_all_models(self):
        """Load all models at once"""
        logger.info("Loading all models...")
        
        try:
            self.load_text_model()
            self.load_image_model()
            # Multimodal is optional
            try:
                self.load_multimodal_model()
            except:
                logger.warning("Multimodal model not loaded, using fusion logic")
            
            logger.info("All models loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return False
    
    def save_models(self, output_dir="ml-models/trained_models"):
        """Save all models to disk"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save text model
        if 'text_model' in self.models:
            torch.save(
                self.models['text_model'].state_dict(),
                output_path / "text_model_quantized.pt"
            )
            self.models['text_tokenizer'].save_pretrained(
                output_path / "text_tokenizer"
            )
        
        # Save image model
        if 'image_model' in self.models:
            torch.save(
                self.models['image_model'].state_dict(),
                output_path / "image_model_quantized.pt"
            )
        
        # Save multimodal model
        if 'multimodal_model' in self.models:
            torch.save(
                self.models['multimodal_model'].state_dict(),
                output_path / "multimodal_quantized.pt"
            )
        
        logger.info(f"Models saved to {output_path}")
    
    def get_model(self, model_type):
        """Get a specific model"""
        return self.models.get(model_type)


# Global model loader instance
model_loader = ModelLoader()
