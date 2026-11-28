"""
InsightAI ML Evaluation and Benchmark Script
Loads trained models from saved_models/ and runs sample inputs,
reporting inference speed, confidence, and accuracy metrics.
"""
import os
import json
import joblib
import pandas as pd
from train_models import clean_text

def run_evaluation():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(base_dir, "..", "saved_models")
    meta_path = os.path.join(models_dir, "model_metadata.json")

    if not os.path.exists(meta_path):
        print("Models not found. Running training first...")
        from train_models import train_and_evaluate
        train_and_evaluate()

    with open(meta_path) as f:
        metadata = json.load(f)

    print("\n--- InsightAI Model Performance Report ---")
    print(f"Model Suite Version: {metadata['version']}")
    print(f"Trained on: {metadata['trained_at']}")
    print(f"Total Samples: {metadata['total_training_samples']}")

    for name, m in metadata["models"].items():
        print(f"\n[{name.upper()}]")
        if "accuracy" in m:
            print(f"  Accuracy:  {m['accuracy'] * 100:.2f}%")
            print(f"  Precision: {m['precision'] * 100:.2f}%")
            print(f"  Recall:    {m['recall'] * 100:.2f}%")
            print(f"  Macro F1:  {m['f1'] * 100:.2f}%")
        elif "clusters" in m:
            print(f"  Clusters: {m['clusters_count']}")
            for c in m["clusters"]:
                print(f"    - {c['theme']}: {', '.join(c['keywords'][:5])}")

    # Test Live Sample
    spam_model = joblib.load(os.path.join(models_dir, "spam_model.joblib"))
    sent_model = joblib.load(os.path.join(models_dir, "sentiment_model.joblib"))
    emo_model = joblib.load(os.path.join(models_dir, "emotion_model.joblib"))
    cat_model = joblib.load(os.path.join(models_dir, "category_model.joblib"))
    priority_model = joblib.load(os.path.join(models_dir, "priority_model.joblib"))

    test_sample = "The mobile app crashes every time I submit my expense report! Please fix this immediately, we are blocked!"
    cleaned = clean_text(test_sample)

    is_spam = bool(spam_model.predict([cleaned])[0])
    sent = sent_model.predict([cleaned])[0]
    sent_prob = max(sent_model.predict_proba([cleaned])[0])
    emo = emo_model.predict([cleaned])[0]
    cat = cat_model.predict([cleaned])[0]

    p_df = pd.DataFrame([{
        "cleaned_text": cleaned,
        "rating": 1,
        "sentiment": sent,
        "category": cat
    }])
    priority = priority_model.predict(p_df)[0]

    print("\n--- Live Test Inference ---")
    print(f"Input: '{test_sample}'")
    print(f"Spam: {is_spam}")
    print(f"Sentiment: {sent} (confidence: {sent_prob:.2f})")
    print(f"Emotion: {emo}")
    print(f"Category: {cat}")
    print(f"Priority: {priority}")
    print("\nModel evaluation completed successfully.")

if __name__ == "__main__":
    run_evaluation()
