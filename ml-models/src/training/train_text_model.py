"""
Text model training script
Fine-tune XLM-RoBERTa on misinformation datasets
"""
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments,
    DataCollatorWithPadding
)
from datasets import load_dataset, Dataset
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_fakenews_data(data_path="data/processed"):
    """Load and prepare FakeNewsNet dataset"""
    logger.info("Loading FakeNewsNet dataset...")
    
    # Load splits
    train_df = pd.read_csv(f"{data_path}/train_split.csv")
    val_df = pd.read_csv(f"{data_path}/val_split.csv")
    test_df = pd.read_csv(f"{data_path}/test_split.csv")
    
    # Convert to HuggingFace datasets
    train_dataset = Dataset.from_pandas(train_df)
    val_dataset = Dataset.from_pandas(val_df)
    test_dataset = Dataset.from_pandas(test_df)
    
    return train_dataset, val_dataset, test_dataset


def preprocess_function(examples, tokenizer, max_length=512):
    """Tokenize text"""
    return tokenizer(
        examples["text"],
        truncation=True,
        padding=True,
        max_length=max_length
    )


def compute_metrics(eval_pred):
    """Compute evaluation metrics"""
    predictions, labels = eval_pred
    predictions = np.argmax(predictions, axis=1)
    
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, predictions, average='binary'
    )
    acc = accuracy_score(labels, predictions)
    
    return {
        'accuracy': acc,
        'f1': f1,
        'precision': precision,
        'recall': recall
    }


def train_text_model(
    model_name="microsoft/xlm-roberta-base",
    output_dir="ml-models/trained_models/text_model",
    num_epochs=3,
    batch_size=16,
    learning_rate=2e-5
):
    """Train text classification model"""
    
    logger.info(f"Training {model_name}...")
    
    # Load tokenizer and model
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_name,
        num_labels=2
    )
    
    # Load datasets
    train_dataset, val_dataset, test_dataset = load_fakenews_data()
    
    # Tokenize
    train_dataset = train_dataset.map(
        lambda x: preprocess_function(x, tokenizer),
        batched=True
    )
    val_dataset = val_dataset.map(
        lambda x: preprocess_function(x, tokenizer),
        batched=True
    )
    
    # Data collator
    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=num_epochs,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size,
        learning_rate=learning_rate,
        weight_decay=0.01,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        logging_dir=f"{output_dir}/logs",
        logging_steps=100,
        warmup_steps=500,
        fp16=torch.cuda.is_available(),
    )
    
    # Trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        tokenizer=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )
    
    # Train
    logger.info("Starting training...")
    trainer.train()
    
    # Evaluate
    logger.info("Evaluating on test set...")
    test_results = trainer.evaluate(test_dataset)
    logger.info(f"Test results: {test_results}")
    
    # Save model
    logger.info(f"Saving model to {output_dir}")
    trainer.save_model(output_dir)
    tokenizer.save_pretrained(output_dir)
    
    # Quantize
    logger.info("Quantizing model...")
    quantized_model = torch.quantization.quantize_dynamic(
        model, {torch.nn.Linear}, dtype=torch.qint8
    )
    
    # Save quantized
    torch.save(
        quantized_model.state_dict(),
        f"{output_dir}/model_quantized.pt"
    )
    
    logger.info("Training complete!")
    return trainer, test_results


if __name__ == "__main__":
    # Train model
    trainer, results = train_text_model()
    
    print("\n" + "="*50)
    print("TRAINING COMPLETE")
    print("="*50)
    print(f"Test Accuracy: {results['eval_accuracy']:.4f}")
    print(f"Test F1: {results['eval_f1']:.4f}")
    print(f"Test Precision: {results['eval_precision']:.4f}")
    print(f"Test Recall: {results['eval_recall']:.4f}")
