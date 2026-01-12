# emotion_detector.py - Put in SAME folder as app.py
import pickle
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
import re
import os
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

class LightweightEmotionDetector:
    """Lightweight emotion detector without complex dependencies"""
    
    def __init__(self):
        self.pipeline = None
        self.emotions = ['happy', 'sad', 'angry', 'stressed', 'anxious', 'neutral']
        self.model_file = 'emotion_model.pkl'
        
    def preprocess_text(self, text):
        """Simple text preprocessing"""
        text = str(text).lower()
        text = re.sub(r'[^a-z\s]', '', text)  # Keep only letters and spaces
        text = re.sub(r'\s+', ' ', text).strip()  # Remove extra spaces
        return text
    
    def create_training_data(self):
        """Create training data"""
        data = {
            'text': [
                # Happy
                "i am so happy today", "feeling joyful and excited", 
                "this is amazing news", "i feel great about this",
                "what a wonderful day", "so delighted with the results",
                "im thrilled with the outcome", "feeling ecstatic",
                "this makes me so cheerful", "overjoyed with happiness",
                
                # Sad
                "i feel so sad and lonely", "this is depressing news",
                "feeling miserable today", "i want to cry",
                "nothing seems to work", "feeling hopeless",
                "this breaks my heart", "feeling down in the dumps",
                "im feeling blue", "tears in my eyes",
                
                # Angry
                "so angry right now", "this makes me furious",
                "irritated by everything", "mad at the situation",
                "filled with rage", "annoyed beyond belief",
                "im fuming with anger", "this pisses me off",
                "so frustrated i could scream", "burning with anger",
                
                # Stressed
                "i am so stressed out", "overwhelmed with work",
                "too much pressure", "cant handle this stress",
                "burned out and exhausted", "so much tension",
                "under immense pressure", "stressed to the max",
                "feeling overwhelmed", "anxiety is killing me",
                
                # Anxious
                "feeling anxious about tomorrow", "nervous about the meeting",
                "worried sick", "panic attack coming",
                "scared of what might happen", "uneasy feeling",
                "my anxiety is through the roof", "feeling panicked",
                "worried about everything", "anxiety overwhelming me",
                
                # Neutral
                "im feeling okay today", "nothing special happening",
                "just a normal day", "feeling alright",
                "everything is fine", "doing okay",
                "neutral mood today", "feeling average",
                "nothing to report", "status quo"
            ],
            'emotion': (
                ['happy'] * 10 + 
                ['sad'] * 10 + 
                ['angry'] * 10 + 
                ['stressed'] * 10 + 
                ['anxious'] * 10 + 
                ['neutral'] * 10
            )
        }
        return data
    
    def train_model(self):
        """Train the model"""
        print("Training emotion detector...")
        
        data = self.create_training_data()
        texts = [self.preprocess_text(t) for t in data['text']]
        labels = data['emotion']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            texts, labels, test_size=0.2, random_state=42
        )
        
        # Create and train pipeline
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=500)),
            ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
        ])
        
        self.pipeline.fit(X_train, y_train)
        
        # Test accuracy
        train_acc = self.pipeline.score(X_train, y_train)
        test_acc = self.pipeline.score(X_test, y_test)
        
        print(f"Train accuracy: {train_acc:.2%}")
        print(f"Test accuracy: {test_acc:.2%}")
        
        # Save model
        self.save_model()
        
        return self
    
    def predict(self, text):
        """Predict emotion from text"""
        if self.pipeline is None:
            self.load_model()
        
        processed = self.preprocess_text(text)
        
        try:
            # Try ML prediction
            emotion = self.pipeline.predict([processed])[0]
            proba = self.pipeline.predict_proba([processed])[0]
            confidence = float(max(proba))
            
            # Get all probabilities
            prob_dict = {}
            for i, cls in enumerate(self.pipeline.classes_):
                prob_dict[cls] = float(proba[i])
            
            return {
                'emotion': emotion,
                'confidence': confidence,
                'probabilities': prob_dict,
                'method': 'ml'
            }
        except:
            # Fallback to rule-based
            return self.rule_based_predict(text)
    
    def rule_based_predict(self, text):
        """Rule-based emotion detection"""
        text = text.lower()
        
        # Keyword matching
        keywords = {
            'happy': {'happy', 'joy', 'excited', 'great', 'good', 'wonderful', 'amazing'},
            'sad': {'sad', 'unhappy', 'depressed', 'lonely', 'crying', 'tears'},
            'angry': {'angry', 'mad', 'furious', 'rage', 'hate', 'annoyed'},
            'stressed': {'stressed', 'overwhelmed', 'pressure', 'tired', 'exhausted'},
            'anxious': {'anxious', 'nervous', 'worried', 'scared', 'panic', 'afraid'}
        }
        
        scores = {emotion: 0 for emotion in self.emotions}
        
        for emotion, words in keywords.items():
            for word in words:
                if word in text:
                    scores[emotion] += 1
        
        # Check for intensity words
        intensity_words = {'very', 'so', 'really', 'extremely'}
        for word in intensity_words:
            if word in text:
                # Boost the emotion after intensity word
                words_list = text.split()
                for i, w in enumerate(words_list):
                    if w == word and i + 1 < len(words_list):
                        next_word = words_list[i + 1]
                        for emotion, kw in keywords.items():
                            if next_word in kw:
                                scores[emotion] += 2
        
        # Determine emotion
        total = sum(scores.values())
        if total > 0:
            emotion = max(scores, key=scores.get)
            confidence = scores[emotion] / total
        else:
            emotion = 'neutral'
            confidence = 0.5
        
        # Create probability distribution
        probabilities = {}
        for emo in self.emotions:
            if emo == emotion:
                probabilities[emo] = confidence
            else:
                probabilities[emo] = (1 - confidence) / (len(self.emotions) - 1)
        
        return {
            'emotion': emotion,
            'confidence': confidence,
            'probabilities': probabilities,
            'method': 'rule_based'
        }
    
    def save_model(self):
        """Save trained model"""
        with open(self.model_file, 'wb') as f:
            pickle.dump(self.pipeline, f)
        print(f"Model saved to {self.model_file}")
    
    def load_model(self):
        """Load trained model"""
        try:
            if os.path.exists(self.model_file):
                with open(self.model_file, 'rb') as f:
                    self.pipeline = pickle.load(f)
                print(f"Model loaded from {self.model_file}")
                return True
            else:
                print(f"Model file not found: {self.model_file}")
                return False
        except Exception as e:
            print(f"Error loading model: {e}")
            return False

class VaderEmotionAnalyzer:
    """VADER sentiment analysis"""
    
    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()
    
    def analyze(self, text):
        """Analyze sentiment"""
        scores = self.analyzer.polarity_scores(text)
        compound = scores['compound']
        
        # Map to emotions
        if compound >= 0.5:
            emotion = 'happy'
            confidence = compound
        elif compound >= 0.1:
            emotion = 'neutral'
            confidence = 0.5
        elif compound <= -0.5:
            emotion = 'angry'
            confidence = abs(compound)
        elif compound <= -0.1:
            emotion = 'sad'
            confidence = abs(compound)
        else:
            emotion = 'neutral'
            confidence = 0.5
        
        return {
            'emotion': emotion,
            'confidence': confidence,
            'scores': scores,
            'method': 'vader'
        }

class HybridEmotionDetector:
    """Combine ML and rule-based detection"""
    
    def __init__(self):
        self.ml_detector = LightweightEmotionDetector()
        self.vader_detector = VaderEmotionAnalyzer()
        
        # Try to load ML model, train if not found
        if not self.ml_detector.load_model():
            print("Training new ML model...")
            self.ml_detector.train_model()
    
    def detect(self, text):
        """Detect emotion using hybrid approach"""
        # Get ML prediction
        ml_result = self.ml_detector.predict(text)
        
        # Get VADER sentiment
        vader_result = self.vader_detector.analyze(text)
        
        # Combine results (simplified)
        # If ML is confident, use it
        if ml_result['confidence'] > 0.7:
            final_emotion = ml_result['emotion']
            final_confidence = ml_result['confidence']
            method = 'ml'
        # If VADER is very confident about strong sentiment, use it
        elif abs(vader_result['scores']['compound']) > 0.6:
            final_emotion = vader_result['emotion']
            final_confidence = vader_result['confidence']
            method = 'vader'
        # Otherwise use ML with lower confidence
        else:
            final_emotion = ml_result['emotion']
            final_confidence = ml_result['confidence'] * 0.7  # Reduce confidence
            method = 'hybrid'
        
        return {
            'emotion': final_emotion,
            'confidence': final_confidence,
            'method': method,
            'ml_result': ml_result,
            'vader_result': vader_result
        }

def test_detector():
    """Test the emotion detector"""
    detector = HybridEmotionDetector()
    
    test_sentences = [
        "I am so happy today!",
        "This makes me very angry",
        "I'm worried about the test",
        "Stressed with work",
        "Feeling sad and lonely",
        "Everything is fine"
    ]
    
    print("\n" + "="*50)
    print("Testing Emotion Detector")
    print("="*50)
    
    for sentence in test_sentences:
        result = detector.detect(sentence)
        print(f"\n'{sentence}'")
        print(f"  Emotion: {result['emotion'].upper()} ({result['confidence']:.1%})")
        print(f"  Method: {result['method']}")

if __name__ == "__main__":
    test_detector()