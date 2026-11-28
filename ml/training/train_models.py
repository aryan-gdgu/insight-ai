"""
InsightAI ML Training Pipeline
Trains production-ready NLP models:
- Sentiment Classifier (Positive, Negative, Neutral)
- Emotion Classifier (Anger, Happiness, Sadness, Frustration, Disappointment, Satisfaction)
- Category Classifier (Technical Issue, Payment Issue, Product Quality, Delivery Issue, Customer Support, Feature Request, General Complaint)
- Priority Classifier (Low, Medium, High, Critical) using text + rating + metadata
- Spam Classifier (Spam vs Genuine)
- Topic Modeling Engine (Sentence embeddings / TF-IDF + MiniBatchKMeans / SVD)
"""
import os
import re
import json
import datetime
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.strip()
    text = re.sub(r'http\S+|www\.\S+', ' url ', text)
    text = re.sub(r'[^\w\s\$\%\@\.\,\!\?\-]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text.lower()

def train_and_evaluate():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "..", "datasets", "feedback_training_data.csv")
    models_dir = os.path.join(base_dir, "..", "saved_models")
    os.makedirs(models_dir, exist_ok=True)

    from dataset_generator import generate_dataset
    df = generate_dataset(750)
    df.to_csv(data_path, index=False)

    df["full_text"] = df["title"].fillna("") + " " + df["description"].fillna("")
    df["cleaned_text"] = df["full_text"].apply(clean_text)

    metadata = {
        "version": "1.0.0",
        "trained_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "total_training_samples": len(df),
        "models": {}
    }

    print("=" * 60)
    print("INSIGHTAI ML TRAINING PIPELINE INITIALIZED")
    print("=" * 60)

    # -------------------------------------------------------------
    # 1. SPAM CLASSIFIER
    # -------------------------------------------------------------
    print("\n[1/6] Training Spam Detection Model...")
    X_spam = df["cleaned_text"]
    y_spam = df["is_spam"].astype(int)

    X_train_s, X_test_s, y_train_s, y_test_s = train_test_split(
        X_spam, y_spam, test_size=0.2, random_state=42, stratify=y_spam
    )

    spam_pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=3000, sublinear_tf=True)),
        ("clf", LogisticRegression(C=2.0, class_weight="balanced", max_iter=500, random_state=42))
    ])
    spam_pipeline.fit(X_train_s, y_train_s)
    y_pred_s = spam_pipeline.predict(X_test_s)

    spam_metrics = {
        "accuracy": round(float(accuracy_score(y_test_s, y_pred_s)), 4),
        "precision": round(float(precision_score(y_test_s, y_pred_s, average="binary", zero_division=0)), 4),
        "recall": round(float(recall_score(y_test_s, y_pred_s, average="binary", zero_division=0)), 4),
        "f1": round(float(f1_score(y_test_s, y_pred_s, average="binary", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test_s, y_pred_s).tolist()
    }
    joblib.dump(spam_pipeline, os.path.join(models_dir, "spam_model.joblib"))
    metadata["models"]["spam"] = spam_metrics
    print(f"Spam Model -> Accuracy: {spam_metrics['accuracy']}, F1: {spam_metrics['f1']}")

    # Filter out spam for sentiment, emotion, category, priority
    clean_df = df[df["is_spam"] == False].copy().reset_index(drop=True)

    # -------------------------------------------------------------
    # 2. SENTIMENT CLASSIFIER
    # -------------------------------------------------------------
    print("\n[2/6] Training Sentiment Analysis Model...")
    X_sent = clean_df["cleaned_text"]
    y_sent = clean_df["sentiment"]

    X_train_sent, X_test_sent, y_train_sent, y_test_sent = train_test_split(
        X_sent, y_sent, test_size=0.2, random_state=42, stratify=y_sent
    )

    sentiment_pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000, sublinear_tf=True)),
        ("clf", LogisticRegression(C=2.0, class_weight="balanced", max_iter=600, random_state=42))
    ])
    sentiment_pipeline.fit(X_train_sent, y_train_sent)
    y_pred_sent = sentiment_pipeline.predict(X_test_sent)

    sent_metrics = {
        "classes": list(sentiment_pipeline.classes_),
        "accuracy": round(float(accuracy_score(y_test_sent, y_pred_sent)), 4),
        "precision": round(float(precision_score(y_test_sent, y_pred_sent, average="macro", zero_division=0)), 4),
        "recall": round(float(recall_score(y_test_sent, y_pred_sent, average="macro", zero_division=0)), 4),
        "f1": round(float(f1_score(y_test_sent, y_pred_sent, average="macro", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test_sent, y_pred_sent, labels=sentiment_pipeline.classes_).tolist()
    }
    joblib.dump(sentiment_pipeline, os.path.join(models_dir, "sentiment_model.joblib"))
    metadata["models"]["sentiment"] = sent_metrics
    print(f"Sentiment Model -> Accuracy: {sent_metrics['accuracy']}, Macro F1: {sent_metrics['f1']}")

    # -------------------------------------------------------------
    # 3. EMOTION CLASSIFIER
    # -------------------------------------------------------------
    print("\n[3/6] Training Emotion Detection Model...")
    X_emo = clean_df["cleaned_text"]
    y_emo = clean_df["emotion"]

    X_train_emo, X_test_emo, y_train_emo, y_test_emo = train_test_split(
        X_emo, y_emo, test_size=0.2, random_state=42, stratify=y_emo
    )

    emotion_pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000, sublinear_tf=True)),
        ("clf", LogisticRegression(C=2.0, max_iter=600, random_state=42))
    ])
    emotion_pipeline.fit(X_train_emo, y_train_emo)
    y_pred_emo = emotion_pipeline.predict(X_test_emo)

    emo_metrics = {
        "classes": list(emotion_pipeline.classes_),
        "accuracy": round(float(accuracy_score(y_test_emo, y_pred_emo)), 4),
        "precision": round(float(precision_score(y_test_emo, y_pred_emo, average="macro", zero_division=0)), 4),
        "recall": round(float(recall_score(y_test_emo, y_pred_emo, average="macro", zero_division=0)), 4),
        "f1": round(float(f1_score(y_test_emo, y_pred_emo, average="macro", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test_emo, y_pred_emo, labels=emotion_pipeline.classes_).tolist()
    }
    joblib.dump(emotion_pipeline, os.path.join(models_dir, "emotion_model.joblib"))
    metadata["models"]["emotion"] = emo_metrics
    print(f"Emotion Model -> Accuracy: {emo_metrics['accuracy']}, Macro F1: {emo_metrics['f1']}")

    # -------------------------------------------------------------
    # 4. CATEGORY CLASSIFIER
    # -------------------------------------------------------------
    print("\n[4/6] Training Feedback Category Classifier...")
    X_cat = clean_df["cleaned_text"]
    y_cat = clean_df["category"]

    X_train_cat, X_test_cat, y_train_cat, y_test_cat = train_test_split(
        X_cat, y_cat, test_size=0.2, random_state=42, stratify=y_cat
    )

    category_pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000, sublinear_tf=True)),
        ("clf", LogisticRegression(C=2.5, max_iter=700, random_state=42))
    ])
    category_pipeline.fit(X_train_cat, y_train_cat)
    y_pred_cat = category_pipeline.predict(X_test_cat)

    cat_metrics = {
        "classes": list(category_pipeline.classes_),
        "accuracy": round(float(accuracy_score(y_test_cat, y_pred_cat)), 4),
        "precision": round(float(precision_score(y_test_cat, y_pred_cat, average="macro", zero_division=0)), 4),
        "recall": round(float(recall_score(y_test_cat, y_pred_cat, average="macro", zero_division=0)), 4),
        "f1": round(float(f1_score(y_test_cat, y_pred_cat, average="macro", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test_cat, y_pred_cat, labels=category_pipeline.classes_).tolist()
    }
    joblib.dump(category_pipeline, os.path.join(models_dir, "category_model.joblib"))
    metadata["models"]["category"] = cat_metrics
    print(f"Category Model -> Accuracy: {cat_metrics['accuracy']}, Macro F1: {cat_metrics['f1']}")

    # -------------------------------------------------------------
    # 5. MULTI-FEATURE PRIORITY PREDICTION PIPELINE
    # Combines text TF-IDF + rating + sentiment + category
    # -------------------------------------------------------------
    print("\n[5/6] Training Supervised Priority Classifier...")
    X_priority_df = clean_df[["cleaned_text", "rating", "sentiment", "category"]]
    y_priority = clean_df["priority"]

    X_train_p, X_test_p, y_train_p, y_test_p = train_test_split(
        X_priority_df, y_priority, test_size=0.2, random_state=42, stratify=y_priority
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("text", TfidfVectorizer(ngram_range=(1, 2), max_features=3000), "cleaned_text"),
            ("num", StandardScaler(), ["rating"]),
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["sentiment", "category"])
        ]
    )

    priority_pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("clf", RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42))
    ])
    priority_pipeline.fit(X_train_p, y_train_p)
    y_pred_p = priority_pipeline.predict(X_test_p)

    priority_metrics = {
        "classes": list(priority_pipeline.classes_),
        "accuracy": round(float(accuracy_score(y_test_p, y_pred_p)), 4),
        "precision": round(float(precision_score(y_test_p, y_pred_p, average="macro", zero_division=0)), 4),
        "recall": round(float(recall_score(y_test_p, y_pred_p, average="macro", zero_division=0)), 4),
        "f1": round(float(f1_score(y_test_p, y_pred_p, average="macro", zero_division=0)), 4),
        "confusion_matrix": confusion_matrix(y_test_p, y_pred_p, labels=priority_pipeline.classes_).tolist()
    }
    joblib.dump(priority_pipeline, os.path.join(models_dir, "priority_model.joblib"))
    metadata["models"]["priority"] = priority_metrics
    print(f"Priority Model -> Accuracy: {priority_metrics['accuracy']}, Macro F1: {priority_metrics['f1']}")

    # -------------------------------------------------------------
    # 6. TOPIC MODELING & CLUSTERING ENGINE
    # -------------------------------------------------------------
    print("\n[6/6] Fitting Topic Modeling & Semantic Clustering Engine...")
    topic_tfidf = TfidfVectorizer(max_features=2000, stop_words="english", ngram_range=(1, 2))
    X_tfidf_topic = topic_tfidf.fit_transform(clean_df["cleaned_text"])

    n_clusters = 6
    kmeans = MiniBatchKMeans(n_clusters=n_clusters, random_state=42, batch_size=64, n_init="auto")
    kmeans.fit(X_tfidf_topic)

    order_centroids = kmeans.cluster_centers_.argsort()[:, ::-1]
    terms = topic_tfidf.get_feature_names_out()

    topics = []
    cluster_labels = [
        "Billing & Charges",
        "System Stability & Crashes",
        "Customer Experience & Polish",
        "Hardware & Delivery Logistics",
        "Support Responsiveness",
        "Platform Features & Integrations"
    ]

    for i in range(n_clusters):
        top_words = [terms[ind] for ind in order_centroids[i, :7]]
        topics.append({
            "cluster_id": i,
            "theme": cluster_labels[i] if i < len(cluster_labels) else f"Topic {i+1}",
            "keywords": top_words
        })

    topic_engine = {
        "vectorizer": topic_tfidf,
        "kmeans": kmeans,
        "topics": topics
    }
    joblib.dump(topic_engine, os.path.join(models_dir, "topic_model.joblib"))
    metadata["models"]["topic_modeling"] = {
        "clusters_count": n_clusters,
        "clusters": topics
    }
    print(f"Topic Model -> Extracted {n_clusters} dynamic feedback clusters.")

    # Save complete metadata
    meta_path = os.path.join(models_dir, "model_metadata.json")
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print("\n" + "=" * 60)
    print("ALL ML MODELS TRAINED, EVALUATED, AND SAVED SUCCESSFULLY")
    print(f"Metadata saved to: {meta_path}")
    print("=" * 60)
    return metadata

if __name__ == "__main__":
    train_and_evaluate()
