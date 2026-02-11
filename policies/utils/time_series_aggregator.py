"""
Time Series Aggregator - Aggregate feedback data for trend analysis.
"""

from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Avg, Count
from .impact_calculator import ImpactCalculator


class TimeSeriesAggregator:
    """Aggregator for time-series data and trend analysis."""

    @staticmethod
    def aggregate_daily_data(policy, days=30):
        """
        Aggregate feedback data by day for the specified period.

        Args:
            policy: Policy model instance
            days (int): Number of days to aggregate

        Returns:
            list: List of daily aggregated data dictionaries
        """
        from ..models import Feedback, TimeSeriesData

        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days)

        # Get feedback grouped by date
        feedbacks = Feedback.objects.filter(
            policy=policy,
            submission_date__date__gte=start_date,
            submission_date__date__lte=end_date
        )

        # Group by date
        daily_data = {}
        for feedback in feedbacks:
            date = feedback.submission_date.date()
            if date not in daily_data:
                daily_data[date] = {
                    'feedbacks': [],
                    'sentiments': [],
                    'ratings': []
                }
            daily_data[date]['feedbacks'].append(feedback)
            daily_data[date]['sentiments'].append(feedback.sentiment_score)
            daily_data[date]['ratings'].append(feedback.rating)

        # Create time series records
        time_series_list = []
        for date, data in sorted(daily_data.items()):
            avg_sentiment = sum(data['sentiments']) / len(data['sentiments']) if data['sentiments'] else 0
            avg_rating = sum(data['ratings']) / len(data['ratings']) if data['ratings'] else 0

            # Get or create time series data
            ts, created = TimeSeriesData.objects.get_or_create(
                policy=policy,
                date=date,
                defaults={
                    'avg_sentiment': round(avg_sentiment, 3),
                    'avg_rating': round(avg_rating, 2),
                    'feedback_count': len(data['feedbacks']),
                    'impact_score': 0  # Will be updated
                }
            )

            if not created:
                ts.avg_sentiment = round(avg_sentiment, 3)
                ts.avg_rating = round(avg_rating, 2)
                ts.feedback_count = len(data['feedbacks'])
                ts.save()

            time_series_list.append(ts)

        # Calculate impact scores for each day
        for ts in time_series_list:
            # Simple daily impact calculation
            daily_score = (
                ((ts.avg_rating / 5) * 60) +
                (((ts.avg_sentiment + 1) / 2) * 40)  # Convert -1 to 1 scale to 0-100
            )
            ts.impact_score = round(daily_score, 1)
            ts.save()

        return time_series_list

    @staticmethod
    def get_trend_data(policy, days=30):
        """
        Get formatted trend data for charts.

        Args:
            policy: Policy model instance
            days (int): Number of days of data

        Returns:
            dict: {
                'dates': list of date strings,
                'sentiments': list of sentiment scores,
                'ratings': list of ratings,
                'feedback_counts': list of counts,
                'impact_scores': list of impact scores
            }
        """
        from ..models import TimeSeriesData

        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days)

        time_series = TimeSeriesData.objects.filter(
            policy=policy,
            date__gte=start_date,
            date__lte=end_date
        ).order_by('date')

        return {
            'dates': [ts.date.strftime('%Y-%m-%d') for ts in time_series],
            'sentiments': [ts.avg_sentiment for ts in time_series],
            'ratings': [ts.avg_rating for ts in time_series],
            'feedback_counts': [ts.feedback_count for ts in time_series],
            'impact_scores': [ts.impact_score for ts in time_series]
        }

    @staticmethod
    def aggregate_all_policies(days=30):
        """
        Aggregate time series data for all policies.

        Args:
            days (int): Number of days to aggregate
        """
        from ..models import Policy

        policies = Policy.objects.all()
        for policy in policies:
            TimeSeriesAggregator.aggregate_daily_data(policy, days)

    @staticmethod
    def detect_trend(policy, days=30):
        """
        Detect the trend direction for a policy.

        Args:
            policy: Policy model instance
            days (int): Number of days to analyze

        Returns:
            dict: {
                'direction': 'improving'/'stable'/'declining',
                'change': float (percentage change),
                'description': str
            }
        """
        trend_data = TimeSeriesAggregator.get_trend_data(policy, days)
        scores = trend_data['impact_scores']

        if len(scores) < 3:
            return {
                'direction': 'insufficient_data',
                'change': 0,
                'description': 'Insufficient data for trend analysis'
            }

        # Compare first third vs last third
        split_point = len(scores) // 3
        early_avg = sum(scores[:split_point]) / split_point if split_point > 0 else scores[0]
        late_avg = sum(scores[-split_point:]) / split_point if split_point > 0 else scores[-1]

        change = late_avg - early_avg
        change_percent = (change / early_avg * 100) if early_avg > 0 else 0

        if change > 5:
            direction = 'improving'
            description = f'Policy impact has improved by {abs(change_percent):.1f}% over the period'
        elif change < -5:
            direction = 'declining'
            description = f'Policy impact has declined by {abs(change_percent):.1f}% over the period'
        else:
            direction = 'stable'
            description = 'Policy impact has remained relatively stable'

        return {
            'direction': direction,
            'change': round(change, 1),
            'change_percent': round(change_percent, 1),
            'description': description
        }
