import re
import nltk
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)

_lemmatizer = WordNetLemmatizer()

_STOP_WORDS = {
    'is', 'and', 'the', 'a', 'are', 'i', 'it', 'in', 'on', 'at',
    'to', 'for', 'of', 'with', 'do', 'you', 'me', 'my', 'we', 'our',
    'your', 'this', 'that', 'an', 'be', 'has', 'have', 'was', 'were',
}


def preprocess(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    tokens = word_tokenize(text)
    tokens = [
        _lemmatizer.lemmatize(t)
        for t in tokens
        if t not in _STOP_WORDS and len(t) > 1
    ]
    return ' '.join(tokens)
