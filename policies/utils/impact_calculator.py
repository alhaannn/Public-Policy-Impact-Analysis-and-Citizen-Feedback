"""
Impact Score Calculator - Calculate policy impact scores based on feedback analysis.
"""

from datetime import datetime, timedelta
from django.utils import timezone
from .sentiment_analyzer import SentimentAnalyzer


class ImpactCalculator:
    """Calculator for policy impact scores."""

    @staticmethod
    def calculate_impact_score(policy):
        """
        Calculate overall impact score for a policy.

        Scoring Algorithm:
        - Average Rating (40%): Mean rating normalized to 0-100
        - Sentiment Distribution (30%): Positive feedback percentage
        - Engagement Factor (20%): Feedback count (normalized with diminishing returns)
        - Freshness Factor (10%): Recent activity weight

        Args:
            policy: Policy model instance

        Returns:
            dict: {
                'overall_score': float (0-100),
                'rating_score': float,
                'sentiment_score': float,
                'engagement_score': float,
                'freshness_score': float,
                'breakdown': dict
            }
        """
        from ..models import Feedback, ImpactScore

        feedbacks = Feedback.objects.filter(policy=policy)

        if not feedbacks.exists():
            return {
                'overall_score': 0.0,
                'rating_score': 0.0,
                'sentiment_score': 0.0,
                'engagement_score': 0.0,
                'freshness_score': 0.0,
                'breakdown': {}
            }

        # 1. Rating Score (40% weight) - Average rating / 5 * 100
        avg_rating = sum(f.rating for f in feedbacks) / feedbacks.count()
        rating_score = (avg_rating / 5.0) * 100

        # 2. Sentiment Score (30% weight) - Positive percentage
        sentiment_counts = {
            'positive': feedbacks.filter(sentiment_label='positive').count(),
            'negative': feedbacks.filter(sentiment_label='negative').count(),
            'neutral': feedbacks.filter(sentiment_label='neutral').count()
        }

        total = feedbacks.count()
        positive_percentage = (sentiment_counts['positive'] / total) * 100 if total > 0 else 0
        sentiment_score = positive_percentage

        # 3. Engagement Score (20% weight) - Feedback count with log scale
        # Using log to avoid excessive weight from very high counts
        import math
        feedback_count = total
        # Logarithmic scale: log(count + 1) / log(51) * 100 (assumes 50 is excellent)
        engagement_score = min(100, (math.log(feedback_count + 1) / math.log(51)) * 100)

        # 4. Freshness Score (10% weight) - Recent activity
        now = timezone.now()
        recent_threshold = now - timedelta(days=30)
        recent_count = feedbacks.filter(submission_date__gte=recent_threshold).count()

        # Score based on recent activity (max if 20+ recent feedbacks)
        freshness_score = min(100, (recent_count / 20) * 100)

        # Calculate weighted overall score
        overall_score = (
            (rating_score * 0.40) +
            (sentiment_score * 0.30) +
            (engagement_score * 0.20) +
            (freshness_score * 0.10)
        )

        return {
            'overall_score': round(overall_score, 1),
            'rating_score': round(rating_score, 1),
            'sentiment_score': round(sentiment_score, 1),
            'engagement_score': round(engagement_score, 1),
            'freshness_score': round(freshness_score, 1),
            'breakdown': {
                'average_rating': round(avg_rating, 2),
                'total_feedback': feedback_count,
                'positive_percentage': round(positive_percentage, 1),
                'negative_percentage': round((sentiment_counts['negative'] / total) * 100, 1) if total > 0 else 0,
                'neutral_percentage': round((sentiment_counts['neutral'] / total) * 100, 1) if total > 0 else 0,
                'recent_feedback_30d': recent_count
            }
        }

    @staticmethod
    def update_impact_score(policy):
        """
        Update or create ImpactScore for a policy.

        Args:
            policy: Policy model instance

        Returns:
            ImpactScore: Updated or created ImpactScore instance
        """
        from ..models import ImpactScore

        score_data = ImpactCalculator.calculate_impact_score(policy)
        breakdown = score_data.get('breakdown', {})

        # Default values when no feedback exists
        default_values = {
            'overall_impact_score': score_data.get('overall_score', 0.0),
            'sentiment_distribution': {
                'positive': breakdown.get('positive_percentage', 0),
                'negative': breakdown.get('negative_percentage', 0),
                'neutral': breakdown.get('neutral_percentage', 0)
            },
            'average_rating': breakdown.get('average_rating', 0.0),
            'total_feedback_count': breakdown.get('total_feedback', 0),
            'positive_percentage': breakdown.get('positive_percentage', 0),
            'negative_percentage': breakdown.get('negative_percentage', 0),
            'neutral_percentage': breakdown.get('neutral_percentage', 0)
        }

        # Get or create impact score
        impact_score, created = ImpactScore.objects.get_or_create(
            policy=policy,
            defaults=default_values
        )

        # Update if not newly created
        if not created:
            impact_score.overall_impact_score = default_values['overall_impact_score']
            impact_score.sentiment_distribution = default_values['sentiment_distribution']
            impact_score.average_rating = default_values['average_rating']
            impact_score.total_feedback_count = default_values['total_feedback_count']
            impact_score.positive_percentage = default_values['positive_percentage']
            impact_score.negative_percentage = default_values['negative_percentage']
            impact_score.neutral_percentage = default_values['neutral_percentage']
            impact_score.save()

        return impact_score

    @staticmethod
    def get_all_policy_scores():
        """
        Get impact scores for all policies.

        Returns:
            QuerySet: All ImpactScore objects with related policy
        """
        from ..models import ImpactScore
        return ImpactScore.objects.select_related('policy').all()

    @staticmethod
    def get_top_policies(limit=5):
        """
        Get top performing policies by impact score.

        Args:
            limit (int): Number of policies to return

        Returns:
            list: List of (policy, score) tuples
        """
        from ..models import ImpactScore
        return list(
            ImpactScore.objects
            .select_related('policy')
            .order_by('-overall_impact_score')[:limit]
        )

    @staticmethod
    def get_bottom_policies(limit=5):
        """
        Get lowest performing policies by impact score.

        Args:
            limit (int): Number of policies to return

        Returns:
            list: List of (policy, score) tuples
        """
        from ..models import ImpactScore
        return list(
            ImpactScore.objects
            .select_related('policy')
            .order_by('overall_impact_score')[:limit]
        )
