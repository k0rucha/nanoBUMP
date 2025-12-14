import MeCab
import pandas as pd
import numpy as np
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline

MODEL_PATH = 'model.pkl'

class TaskPredictor:
    def __init__(self):
        self.tagger = MeCab.Tagger()
        self.model = None
        # Attempt to load existing model
        if os.path.exists(MODEL_PATH):
            try:
                with open(MODEL_PATH, 'rb') as f:
                    self.model = pickle.load(f)
            except:
                pass

    def tokenize(self, text):
        # Extract nouns and verbs for better features
        node = self.tagger.parseToNode(text)
        words = []
        while node:
            if node.surface:
                 # You can filter by part of speech here if needed
                 words.append(node.surface)
            node = node.next
        return ' '.join(words)

    def train(self, logs):
        # logs: list of dict {'title': str, 'duration': float, 'focus_level': int}
        if not logs:
            return

        df = pd.DataFrame(logs)
        
        # Calculate 'Target Effort'
        # If focus is low, actual time was longer than 'needed'.
        # Effort = Duration * (Focus / 100)
        # However, if focus is 0, we shouldn't make effort 0. Let's clip focus or add bias.
        # User request: "ask user how concentrated they were".
        # If I worked 60 mins at 50% focus, maybe it should have taken 30 mins?
        # Yes, Effort = 60 * 0.5 = 30.
        
        df['focus_level'] = df['focus_level'].clip(lower=10) # Avoid 0
        df['normalized_duration'] = df['duration'] * (df['focus_level'] / 100.0)

        # Simple Outlier filtering: Remove top 5% extreme durations if we have enough data
        if len(df) > 5:
             q_high = df['normalized_duration'].quantile(0.95)
             df = df[df['normalized_duration'] <= q_high]

        X_text = df['title'].apply(self.tokenize)
        y = df['normalized_duration']

        # Pipeline: TF-IDF -> Ridge Regression
        # Ridge is good for avoiding overfitting with sparse text data
        pipeline = make_pipeline(
            TfidfVectorizer(),
            Ridge(alpha=1.0)
        )
        
        pipeline.fit(X_text, y)
        self.model = pipeline
        
        with open(MODEL_PATH, 'wb') as f:
            pickle.dump(self.model, f)

    def predict(self, title):
        if not self.model:
            return 15.0 # Default guess (15 mins)
        
        tokenized = self.tokenize(title)
        try:
            prediction = self.model.predict([tokenized])[0]
            return max(1.0, prediction) # Ensure positive time
        except:
             return 15.0

    def explain(self, title):
        """Returns a list of (word, contribution) tuples."""
        if not self.model:
             return []
        
        try:
            vectorizer = self.model.named_steps['tfidfvectorizer']
            regressor = self.model.named_steps['ridge']
            
            # Map word -> coefficient
            feature_names = vectorizer.get_feature_names_out()
            coefs = regressor.coef_
            
            # Create a lookup for coefficients
            # Note: This is global model importance. 
            # Ideally we want local importance (how much did THIS specific word add to THIS prediction?)
            # Given linear model: Prediction = Sum(x_i * coef_i) + intercept
            # So contribution of word i = (TFIDF of word i in this text) * coef_i
            
            tokenized = self.tokenize(title)
            # Transform just this text to get TFIDF values
            tfidf_matrix = vectorizer.transform([tokenized])
            
            contributions = []
            # tfidf_matrix is sparse. Iterate over non-zero elements.
            feature_index = tfidf_matrix.indices
            tfidf_data = tfidf_matrix.data
            
            for idx, val in zip(feature_index, tfidf_data):
                word = feature_names[idx]
                coef = coefs[idx]
                contribution = val * coef
                contributions.append({
                    'word': word,
                    'coefficient': float(coef), # General tendency
                    'contribution': float(contribution) # Specific impact in this query
                })
            
            # Sort by absolute contribution magnitude
            contributions.sort(key=lambda x: abs(x['contribution']), reverse=True)
            return contributions
        except Exception as e:
            print(f"Explain error: {e}")
            return []

predictor = TaskPredictor()
