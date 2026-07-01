import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import os

# Download NLTK resources gracefully
def ensure_nltk_resources():
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
    try:
        nltk.data.find('tokenizers/punkt_tab')
    except LookupError:
        nltk.download('punkt_tab', quiet=True)
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords', quiet=True)
    try:
        nltk.data.find('corpora/wordnet')
    except LookupError:
        nltk.download('wordnet', quiet=True)

# Ensure resources are available upon import
ensure_nltk_resources()

lemmatizer = WordNetLemmatizer()

try:
    stop_words = set(stopwords.words('english'))
except Exception:
    stop_words = set()

def clean_text(text: str) -> str:
    """
    Advanced text cleaning: lowercase, punctuation removal, tokenization, 
    stopword removal, and lemmatization.
    """
    if not isinstance(text, str) or not text.strip():
        return ""
    
    # Lowercase
    text = text.lower()
    
    # Remove punctuation, numbers, and special characters
    text = re.sub(r'[^a-z\s]', ' ', text)
    
    # Tokenize
    try:
        tokens = word_tokenize(text)
    except Exception:
        # Fallback if punkt fails
        tokens = text.split()
    
    # Remove stopwords and lemmatize
    cleaned_tokens = [
        lemmatizer.lemmatize(word) 
        for word in tokens 
        if word not in stop_words and len(word) > 1
    ]
    
    return ' '.join(cleaned_tokens)
