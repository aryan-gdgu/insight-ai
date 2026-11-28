"""
InsightAI Production ML Inference Engine
Loads trained scikit-learn & NLP pipelines from saved_models/
Provides real-time predictions for:
- Sentiment (Positive, Negative, Neutral) + confidence score
- Emotion (Anger, Happiness, Sadness, Frustration, Disappointment, Satisfaction)
- Automatic Feedback Category (Technical, Payment, Product, Delivery, Support, Feature Request, Complaint)
- Supervised Priority (Low, Medium, High, Critical)
- Spam & Suspicious Content Detection + Duplicate Detection
- Dynamic Topic Clustering
"""
import os
import re
import json
import logging
from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
import joblib

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.strip()
    text = re.sub(r'http\S+|www\.\S+', ' url ', text)
    text = re.sub(r'[^\w\s\$\%\@\.\,\!\?\-]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text.lower()

class MLInferenceEngine:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(MLInferenceEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, models_dir: Optional[str] = None):
        if self._initialized:
            return
        
        if not models_dir:
            # Default to relative path from backend/app/ml
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.models_dir = os.path.abspath(os.path.join(base_dir, "..", "..", "..", "ml", "saved_models"))
        else:
            self.models_dir = os.path.abspath(models_dir)

        self.spam_model = None
        self.sentiment_model = None
        self.emotion_model = None
        self.category_model = None
        self.priority_model = None
        self.topic_model = None
        self.metadata = {}

        self.load_models()
        self._initialized = True

    def load_models(self):
        try:
            meta_path = os.path.join(self.models_dir, "model_metadata.json")
            if os.path.exists(meta_path):
                with open(meta_path) as f:
                    self.metadata = json.load(f)

            self.spam_model = joblib.load(os.path.join(self.models_dir, "spam_model.joblib"))
            self.sentiment_model = joblib.load(os.path.join(self.models_dir, "sentiment_model.joblib"))
            self.emotion_model = joblib.load(os.path.join(self.models_dir, "emotion_model.joblib"))
            self.category_model = joblib.load(os.path.join(self.models_dir, "category_model.joblib"))
            self.priority_model = joblib.load(os.path.join(self.models_dir, "priority_model.joblib"))
            self.topic_model = joblib.load(os.path.join(self.models_dir, "topic_model.joblib"))
            logger.info("All ML models loaded successfully.")
        except Exception as e:
            logger.error(f"Error loading ML models from {self.models_dir}: {e}")

    def predict_sentiment(self, text: str) -> Dict[str, Any]:
        cleaned = clean_text(text)
        if not self.sentiment_model:
            return {"sentiment": "Neutral", "confidence": 0.5, "model_info": "fallback"}
        
        preds = self.sentiment_model.predict([cleaned])[0]
        probs = self.sentiment_model.predict_proba([cleaned])[0]
        classes = list(self.sentiment_model.classes_)
        conf = float(np.max(probs))
        
        prob_dict = {classes[i]: round(float(probs[i]), 3) for i in range(len(classes))}
        return {
            "sentiment": str(preds),
            "confidence": round(conf, 3),
            "probabilities": prob_dict,
            "model_info": f"InsightAI-Sentiment-v{self.metadata.get('version', '1.0.0')}"
        }

    def predict_emotion(self, text: str) -> Dict[str, Any]:
        cleaned = clean_text(text)
        if not self.emotion_model:
            return {"emotion": "Satisfaction", "confidence": 0.5}
        
        preds = self.emotion_model.predict([cleaned])[0]
        probs = self.emotion_model.predict_proba([cleaned])[0]
        classes = list(self.emotion_model.classes_)
        conf = float(np.max(probs))
        prob_dict = {classes[i]: round(float(probs[i]), 3) for i in range(len(classes))}
        return {
            "emotion": str(preds),
            "confidence": round(conf, 3),
            "probabilities": prob_dict
        }

    def predict_category(self, text: str) -> Dict[str, Any]:
        cleaned = clean_text(text)
        if not self.category_model:
            return {"category": "General Complaint", "confidence": 0.5}
        
        preds = self.category_model.predict([cleaned])[0]
        probs = self.category_model.predict_proba([cleaned])[0]
        classes = list(self.category_model.classes_)
        conf = float(np.max(probs))
        prob_dict = {classes[i]: round(float(probs[i]), 3) for i in range(len(classes))}
        return {
            "category": str(preds),
            "confidence": round(conf, 3),
            "probabilities": prob_dict
        }

    def predict_priority(self, text: str, rating: int, sentiment: str, category: str) -> Dict[str, Any]:
        cleaned = clean_text(text)
        if not self.priority_model:
            # Fallback heuristic
            if rating <= 1 or sentiment == "Negative":
                return {"priority": "High", "confidence": 0.7}
            return {"priority": "Medium", "confidence": 0.7}
        
        df = pd.DataFrame([{
            "cleaned_text": cleaned,
            "rating": rating,
            "sentiment": sentiment,
            "category": category
        }])
        
        preds = self.priority_model.predict(df)[0]
        probs = self.priority_model.predict_proba(df)[0]
        classes = list(self.priority_model.classes_)
        conf = float(np.max(probs))
        prob_dict = {classes[i]: round(float(probs[i]), 3) for i in range(len(classes))}
        return {
            "priority": str(preds),
            "confidence": round(conf, 3),
            "probabilities": prob_dict
        }

    def check_spam_and_duplicate(self, text: str, existing_texts: Optional[List[str]] = None) -> Dict[str, Any]:
        cleaned = clean_text(text)
        is_spam = False
        spam_confidence = 0.0
        reasons = []

        # 1. ML Spam Classifier
        if self.spam_model:
            pred_spam = bool(self.spam_model.predict([cleaned])[0])
            probs = self.spam_model.predict_proba([cleaned])[0]
            spam_confidence = float(probs[1]) if len(probs) > 1 else 0.5
            if pred_spam:
                is_spam = True
                reasons.append("ML spam probability exceeded threshold.")

        # 2. Heuristic checks
        # Excessive links or spam keywords
        links = re.findall(r'http\S+|www\.\S+', text)
        if len(links) >= 2:
            is_spam = True
            reasons.append("Multiple external URLs detected.")

        # Gibberish / repetitive characters
        if re.search(r'(.)\1{6,}', text):
            is_spam = True
            reasons.append("Repetitive character pattern detected.")

        # Duplicate similarity check
        is_duplicate = False
        similarity_score = 0.0
        if existing_texts:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity
            
            try:
                corpus = [cleaned] + [clean_text(t) for t in existing_texts[-100:] if t]
                if len(corpus) > 1:
                    vec = TfidfVectorizer().fit_transform(corpus)
                    sims = cosine_similarity(vec[0:1], vec[1:]).flatten()
                    max_sim = float(np.max(sims)) if len(sims) > 0 else 0.0
                    similarity_score = round(max_sim, 3)
                    if max_sim > 0.88:
                        is_duplicate = True
                        reasons.append(f"Near-duplicate text detected (similarity {max_sim:.2f}).")
            except Exception as e:
                logger.warning(f"Error during duplicate similarity check: {e}")

        return {
            "is_spam": is_spam or is_duplicate,
            "is_duplicate": is_duplicate,
            "spam_confidence": round(spam_confidence, 3),
            "duplicate_similarity": similarity_score,
            "reasons": reasons
        }

    def assign_topic_cluster(self, text: str) -> Dict[str, Any]:
        cleaned = clean_text(text)
        if not self.topic_model:
            return {"topic_cluster": 0, "topic_theme": "General Feedback", "keywords": []}
        
        try:
            vec = self.topic_model["vectorizer"]
            kmeans = self.topic_model["kmeans"]
            topics = self.topic_model["topics"]
            
            X = vec.transform([cleaned])
            cluster_id = int(kmeans.predict(X)[0])
            topic_info = next((t for t in topics if t["cluster_id"] == cluster_id), None)
            
            return {
                "cluster_id": cluster_id,
                "theme": topic_info["theme"] if topic_info else f"Cluster {cluster_id}",
                "keywords": topic_info["keywords"] if topic_info else []
            }
        except Exception as e:
            logger.warning(f"Error assigning topic cluster: {e}")
            return {"cluster_id": 0, "theme": "General Feedback", "keywords": []}

    def predict_full_pipeline(
        self,
        title: str,
        description: str,
        rating: int,
        existing_texts: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Runs complete end-to-end multi-task inference on feedback."""
        full_text = f"{title} {description}"
        
        # Check spam & duplicate
        spam_result = self.check_spam_and_duplicate(full_text, existing_texts)
        
        # Sentiment
        sentiment_res = self.predict_sentiment(full_text)
        
        # Emotion
        emotion_res = self.predict_emotion(full_text)
        
        # Category
        category_res = self.predict_category(full_text)
        
        # Priority (supervised using text + rating + sentiment + category)
        priority_res = self.predict_priority(
            text=full_text,
            rating=rating,
            sentiment=sentiment_res["sentiment"],
            category=category_res["category"]
        )
        
        # Topic Cluster
        topic_res = self.assign_topic_cluster(full_text)
        
        return {
            "is_spam": spam_result["is_spam"],
            "spam_confidence": spam_result["spam_confidence"],
            "is_duplicate": spam_result["is_duplicate"],
            "spam_reasons": spam_result["reasons"],
            "sentiment": sentiment_res["sentiment"],
            "sentiment_confidence": sentiment_res["confidence"],
            "sentiment_probabilities": sentiment_res["probabilities"],
            "emotion": emotion_res["emotion"],
            "emotion_confidence": emotion_res["confidence"],
            "predicted_category": category_res["category"],
            "category_confidence": category_res["confidence"],
            "priority": priority_res["priority"],
            "priority_confidence": priority_res["confidence"],
            "topic_cluster_id": topic_res["cluster_id"],
            "topic_theme": topic_res["theme"],
            "topic_keywords": topic_res["keywords"],
            "model_version": self.metadata.get("version", "1.0.0")
        }

# Global singleton
ml_engine = MLInferenceEngine()
