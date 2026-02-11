"""
Sentiment Analysis Utility - Rule-based NLP for feedback sentiment classification.
"""


class SentimentAnalyzer:
    """Rule-based sentiment analyzer for citizen feedback."""

    # Positive words and phrases
    POSITIVE_WORDS = [
        'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic',
        'effective', 'helpful', 'improved', 'improve', 'improving',
        'beneficial', 'positive', 'success', 'successful', 'better',
        'best', 'love', 'happy', 'pleased', 'satisfied', 'thank',
        'thanks', 'appreciate', 'outstanding', 'superb', 'brilliant',
        'exceptional', 'perfect', 'strong', 'recommend', 'impressive',
        'reliable', 'efficient', 'quality', 'innovative', 'progress',
        'achievement', 'advantage', 'impact', 'solve', 'solution',
        'support', 'supportive', 'responsive', 'accessible', 'clear',
        'transparent', 'fair', 'just', 'right', 'working', 'works',
        'fast', 'quick', 'timely', 'easy', 'convenient'
    ]

    # Negative words and phrases
    NEGATIVE_WORDS = [
        'bad', 'poor', 'terrible', 'horrible', 'awful', 'worst',
        'ineffective', 'unhelpful', 'worsened', 'worsen', 'worsening',
        'harmful', 'negative', 'failure', 'fail', 'failed', 'failing',
        'worse', 'hate', 'unhappy', 'disappointed', 'dissatisfied',
        'frustrated', 'frustrating', 'angry', 'annoyed', 'annoying',
        'disappointed', 'disappointing', 'problem', 'issue', 'concern',
        'difficult', 'hard', 'complicated', 'confusing', 'unclear',
        'slow', 'delay', 'delayed', 'expensive', 'costly', 'waste',
        'useless', 'broken', 'wrong', 'error', 'mistake', 'lack',
        'missing', 'incomplete', 'inadequate', 'insufficient', 'limited',
        'unfair', 'unjust', 'biased', 'discrimination', 'unsafe',
        'dangerous', 'risk', 'threat', 'fail', 'failure', 'poorly',
        'never', 'not', "don't", "doesn't", "didn't", "won't", "can't",
        "couldn't", "shouldn't", "wouldn't", "couldn't"
    ]

    # Intensity modifiers
    INTENSITY_BOOSTERS = ['very', 'extremely', 'really', 'absolutely', 'completely', 'totally']
    INTENSITY_DIMINISHERS = ['slightly', 'somewhat', 'a bit', 'a little', 'kind of', 'sort of']

    # Negation words
    NEGATIONS = ['not', 'no', 'never', 'neither', 'nor', "don't", "doesn't", "didn't",
                 "won't", "can't", "couldn't", "shouldn't", "wouldn't"]

    @classmethod
    def analyze_sentiment(cls, text):
        """
        Analyze sentiment of given text.

        Args:
            text (str): Text to analyze

        Returns:
            dict: {
                'sentiment': 'positive'/'negative'/'neutral',
                'score': float (-1.0 to 1.0),
                'confidence': float (0.0 to 1.0)
            }
        """
        if not text:
            return {'sentiment': 'neutral', 'score': 0.0, 'confidence': 0.0}

        # Convert to lowercase and tokenize
        text_lower = text.lower()
        words = text_lower.split()

        positive_count = 0
        negative_count = 0
        negation_active = False

        for i, word in enumerate(words):
            # Remove punctuation
            word = word.strip('.,!?;:"\'')

            # Check for negation
            if word in cls.NEGATIONS:
                negation_active = True
                continue

            # Check intensity
            intensity = 1.0
            if word in cls.INTENSITY_BOOSTERS:
                intensity = 1.5
            elif word in cls.INTENSITY_DIMINISHERS:
                intensity = 0.6

            # Check sentiment
            if word in cls.POSITIVE_WORDS:
                if negation_active:
                    negative_count += intensity
                else:
                    positive_count += intensity
            elif word in cls.NEGATIVE_WORDS:
                if negation_active:
                    positive_count += intensity * 0.5
                else:
                    negative_count += intensity

            # Reset negation after 2 words
            if negation_active and i > 0 and words[i-1] not in cls.NEGATIONS:
                negation_active = False

        # Calculate score
        total_words = len([w for w in words if w.strip('.,!?;:"\'')])
        if total_words == 0:
            return {'sentiment': 'neutral', 'score': 0.0, 'confidence': 0.0}

        # Normalize score by word count (capped)
        score = (positive_count - negative_count) / max(total_words * 0.3, 1)
        score = max(-1.0, min(1.0, score))  # Clamp between -1 and 1

        # Determine sentiment label
        if score > 0.1:
            sentiment = 'positive'
        elif score < -0.1:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        # Calculate confidence based on strength of sentiment
        confidence = min(abs(score) * 2, 1.0)

        return {
            'sentiment': sentiment,
            'score': round(score, 3),
            'confidence': round(confidence, 3)
        }

    @classmethod
    def get_batch_sentiments(cls, texts):
        """
        Analyze sentiment for multiple texts.

        Args:
            texts (list): List of text strings

        Returns:
            list: List of sentiment analysis results
        """
        return [cls.analyze_sentiment(text) for text in texts]
