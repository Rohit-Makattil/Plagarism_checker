# utils/nlp_processor.py - NLP Processing Functions

import spacy
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from langdetect import detect, LangDetectException
from deep_translator import GoogleTranslator
from transformers import pipeline
from textblob import TextBlob
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
from pathlib import Path
import os
import time

class NLPProcessor:
    """Handles all NLP-related processing"""
    
    def __init__(self):
        self.similarity_model = None
        self.nlp = None
        self.paraphrase_model = None
        self.summarizer_model = None
        self.rewriter_model = None
        self.progress = 0
        
        self.charts_dir = Path("static/charts")
        self.charts_dir.mkdir(parents=True, exist_ok=True)
    
    async def initialize(self):
        """Load all NLP models"""
        try:
            print("⏳ Loading Sentence Transformer model...")
            self.similarity_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("   ✅ Sentence Transformer loaded")
            
            print("⏳ Loading spaCy model...")
            self.nlp = spacy.load("en_core_web_sm")
            print("   ✅ spaCy loaded")
            
            print("⏳ Loading Paraphrase model...")
            self.paraphrase_model = pipeline("text2text-generation", 
                                            model="Vamsi/T5_Paraphrase_Paws")
            print("   ✅ Paraphrase model loaded")
            
            print("⏳ Loading Summarizer model...")
            self.summarizer_model = pipeline("summarization", 
                                            model="facebook/bart-large-cnn")
            print("   ✅ Summarizer model loaded")
            
            print("⏳ Loading Rewriter model...")
            self.rewriter_model = pipeline("text2text-generation", 
                                          model="t5-small")
            print("   ✅ Rewriter model loaded")
            
            print("✅ All NLP models loaded successfully!")
            
        except Exception as e:
            print(f"❌ Error loading models: {e}")
            raise
    
    def detect_language(self, text: str) -> str:
        """Detect language"""
        try:
            sample = text[:1000]
            lang = detect(sample)
            return lang
        except LangDetectException:
            return 'en'
        except Exception as e:
            print(f"⚠️  Language detection error: {e}")
            return 'en'
    
    def translate_to_english(self, text: str, source_lang: str) -> str:
        """Translate text to English"""
        try:
            translator = GoogleTranslator(source=source_lang, target='en')
            
            max_chars = 4500
            chunks = [text[i:i+max_chars] for i in range(0, len(text), max_chars)]
            
            translated_chunks = []
            for i, chunk in enumerate(chunks):
                try:
                    translated = translator.translate(chunk)
                    translated_chunks.append(translated)
                except Exception as e:
                    print(f"⚠️  Error translating chunk {i}: {e}")
                    translated_chunks.append(chunk)
            
            return ' '.join(translated_chunks)
        
        except Exception as e:
            print(f"⚠️  Translation error: {e}")
            return text
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity"""
        try:
            self.progress = 10
            
            embedding1 = self.similarity_model.encode([text1])[0]
            self.progress = 40
            
            embedding2 = self.similarity_model.encode([text2])[0]
            self.progress = 70
            
            similarity = cosine_similarity(
                embedding1.reshape(1, -1),
                embedding2.reshape(1, -1)
            )[0][0]
            
            self.progress = 100
            
            return similarity * 100
        except Exception as e:
            print(f"❌ Similarity calculation error: {e}")
            return 0.0
    
    def extract_entities(self, text: str) -> dict:
        """Extract named entities"""
        try:
            doc = self.nlp(text[:50000])
            
            entities = {}
            for ent in doc.ents:
                if ent.label_ not in entities:
                    entities[ent.label_] = []
                entities[ent.label_].append(ent.text)
            
            for key in entities:
                entities[key] = list(set(entities[key]))[:10]
            
            return entities
        except Exception as e:
            print(f"❌ Entity extraction error: {e}")
            return {}
    
    def analyze_sentiment(self, text: str) -> dict:
        """Analyze sentiment of text"""
        try:
            # Limit text for sentiment analysis
            analysis_text = text[:1000]
            blob = TextBlob(analysis_text)
            polarity = blob.sentiment.polarity
            
            # Classify sentiment
            if polarity > 0.1:
                sentiment = "Positive"
                emoji = "😊"
                color = "green"
            elif polarity < -0.1:
                sentiment = "Negative"
                emoji = "😞"
                color = "red"
            else:
                sentiment = "Neutral"
                emoji = "😐"
                color = "gray"
            
            return {
                "sentiment": sentiment,
                "polarity": round(polarity, 3),
                "emoji": emoji,
                "color": color
            }
        except Exception as e:
            print(f"❌ Sentiment analysis error: {e}")
            return {
                "sentiment": "Unknown",
                "polarity": 0,
                "emoji": "❓",
                "color": "gray"
            }
    
    def summarize_text(self, text: str) -> str:
        """Summarize text using BART"""
        try:
            # For very short texts, return as is
            if len(text) < 100:
                return text
            
            # Limit to first 1024 tokens
            words = text.split()[:200]
            truncated_text = ' '.join(words)
            
            summary = self.summarizer_model(truncated_text, max_length=150, min_length=50, do_sample=False)
            return summary[0]['summary_text']
        except Exception as e:
            print(f"❌ Summarization error: {e}")
            return "Could not summarize this text."
    
    def rewrite_text(self, text: str) -> str:
        """Rewrite text to avoid plagiarism"""
        try:
            input_text = text[:512]
            
            result = self.rewriter_model(
                f"rewrite: {input_text}",
                max_length=512,
                num_return_sequences=1
            )
            
            rewritten = result[0]['generated_text']
            return rewritten
        except Exception as e:
            print(f"❌ Rewriting error: {e}")
            return f"Error rewriting text: {str(e)}"
    
    def improve_writing(self, text: str) -> str:
        """Use AI to improve text"""
        try:
            input_text = text[:512]
            
            result = self.paraphrase_model(
                f"paraphrase: {input_text}",
                max_length=512,
                num_return_sequences=1
            )
            
            improved = result[0]['generated_text']
            return improved
        
        except Exception as e:
            return f"Error improving text: {str(e)}"
    
    def generate_histogram(self, similarity_score: float) -> str:
        """Generate histogram"""
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            categories = ['Unique Content', 'Plagiarized Content']
            values = [100 - similarity_score, similarity_score]
            colors = ['#10b981', '#ef4444']
            
            bars = ax.bar(categories, values, color=colors, alpha=0.85, edgecolor='white', linewidth=2)
            
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{value:.1f}%',
                       ha='center', va='bottom', fontsize=14, fontweight='bold', color='white')
            
            ax.set_ylabel('Percentage (%)', fontsize=12, fontweight='bold', color='#4b5563')
            ax.set_title('Plagiarism Detection Analysis', fontsize=16, fontweight='bold', color='#2c3e50')
            ax.set_ylim(0, 110)
            ax.grid(axis='y', alpha=0.2, linestyle='--', color='#bdc3c7')
            ax.set_facecolor('#f8f9fa')
            fig.patch.set_facecolor('white')
            
            ax.text(0.5, 0.95, f'Similarity Score: {similarity_score:.2f}%',
                   transform=ax.transAxes,
                   fontsize=14,
                   ha='center',
                   bbox=dict(boxstyle='round,pad=0.8', facecolor='#3498db', alpha=0.8, edgecolor='white', linewidth=2),
                   color='white',
                   fontweight='bold')
            
            plt.tight_layout()
            
            timestamp = int(time.time())
            filename = f"similarity_{timestamp}.png"
            filepath = self.charts_dir / filename
            
            plt.savefig(filepath, dpi=100, bbox_inches='tight', facecolor='white')
            plt.close()
            
            return str(filepath)
        except Exception as e:
            print(f"❌ Histogram generation error: {e}")
            return ""
    
    def get_progress(self) -> int:
        """Return current progress"""
        return self.progress
