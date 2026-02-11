"""
Topic Extraction Utility - Rule-based keyword analysis for identifying key topics.
"""


class TopicExtractor:
    """Rule-based topic extractor for citizen feedback."""

    # Predefined topic categories with associated keywords
    TOPIC_CATEGORIES = {
        'Infrastructure': {
            'keywords': ['roads', 'transport', 'transportation', 'building', 'maintenance',
                        'infrastructure', 'construction', 'repair', 'facility', 'parking',
                        'bridge', 'highway', 'street', 'sidewalk', 'public transport',
                        'bus', 'train', 'rail', 'metro', 'station', 'airport']
        },
        'Cost': {
            'keywords': ['expensive', 'cheap', 'cost', 'price', 'budget', 'affordable',
                        'pricing', 'fee', 'charge', 'payment', 'money', 'funding',
                        'investment', 'tax', 'free', 'subsidy', 'financial', 'economy']
        },
        'Service Quality': {
            'keywords': ['service', 'staff', 'quality', 'response', 'helpful', 'professional',
                        'courteous', 'rude', 'attitude', 'behavior', 'treatment',
                        'customer service', 'support', 'assistance', 'efficiency',
                        'performance', 'standard', 'excellent', 'poor']
        },
        'Accessibility': {
            'keywords': ['access', 'accessible', 'available', 'location', 'hours', 'reach',
                        'distance', 'nearby', 'convenient', 'remote', 'online', 'digital',
                        'website', 'app', 'mobile', 'disability', 'wheelchair', 'inclusive']
        },
        'Communication': {
            'keywords': ['information', 'notify', 'notification', 'clear', 'transparent',
                        'updates', 'announcement', 'communication', 'inform', 'message',
                        'email', 'sms', 'call', 'contact', 'responsive', 'feedback',
                        'consultation', 'publicity', 'awareness']
        },
        'Safety': {
            'keywords': ['safe', 'safety', 'security', 'danger', 'dangerous', 'risk',
                        'protect', 'protection', 'secure', 'crime', 'accident', 'hazard',
                        'emergency', 'police', 'surveillance', 'lighting', 'patrol']
        },
        'Timing': {
            'keywords': ['delay', 'delayed', 'fast', 'slow', 'timely', 'wait', 'waiting',
                        'time', 'duration', 'schedule', 'deadline', 'prompt', 'quick',
                        'response time', 'urgent', 'immediate', 'speed', 'punctuality']
        },
        'Impact': {
            'keywords': ['effective', 'effect', 'result', 'outcome', 'benefit', 'improve',
                        'improvement', 'impact', 'change', 'difference', 'progress',
                        'success', 'achievement', 'goal', 'objective', 'outcome',
                        'consequence', 'influence', 'work', 'working']
        },
        'Environment': {
            'keywords': ['environment', 'environmental', 'green', 'pollution', 'clean',
                        'waste', 'recycling', 'energy', 'sustainable', 'climate',
                        'carbon', 'emission', 'air quality', 'water', 'noise', 'ecology']
        },
        'Healthcare': {
            'keywords': ['health', 'healthcare', 'medical', 'doctor', 'hospital', 'clinic',
                        'medicine', 'treatment', 'care', 'patient', 'diagnosis',
                        'prescription', 'insurance', 'wellness', 'disease', 'vaccine']
        },
        'Education': {
            'keywords': ['education', 'school', 'teacher', 'student', 'learning', 'curriculum',
                        'training', 'course', 'class', 'university', 'college', 'program',
                        'teaching', 'knowledge', 'skill', 'academic']
        }
    }

    @classmethod
    def extract_topics(cls, text):
        """
        Extract topics from text.

        Args:
            text (str): Text to analyze

        Returns:
            dict: Dictionary with topic names and mention counts
        """
        if not text:
            return {}

        text_lower = text.lower()
        words = text_lower.split()

        found_topics = {}

        for topic_name, topic_data in cls.TOPIC_CATEGORIES.items():
            keywords = topic_data['keywords']
            mentions = 0
            found_keywords = []

            for keyword in keywords:
                # Check for whole word or phrase match
                if keyword in text_lower:
                    # Count occurrences (weighted by keyword length)
                    count = text_lower.count(keyword)
                    mentions += count
                    if count > 0:
                        found_keywords.append(keyword)

            if mentions > 0:
                found_topics[topic_name] = {
                    'mentions': mentions,
                    'keywords': found_keywords[:3]  # Top 3 keywords found
                }

        return found_topics

    @classmethod
    def get_primary_topic(cls, text):
        """
        Get the primary (most mentioned) topic from text.

        Args:
            text (str): Text to analyze

        Returns:
            str: Primary topic name or None
        """
        topics = cls.extract_topics(text)
        if not topics:
            return None

        return max(topics.items(), key=lambda x: x[1]['mentions'])[0]

    @classmethod
    def extract_topics_batch(cls, texts):
        """
        Extract topics from multiple texts.

        Args:
            texts (list): List of text strings

        Returns:
            list: List of topic dictionaries
        """
        return [cls.extract_topics(text) for text in texts]
