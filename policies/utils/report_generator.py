"""
Report Generator - Automated policy evaluation report generation.
"""

from django.utils import timezone
from .impact_calculator import ImpactCalculator
from .topic_extractor import TopicExtractor


class ReportGenerator:
    """Generator for automated policy evaluation reports."""

    @staticmethod
    def generate_report_data(policy):
        """
        Generate comprehensive report data for a policy.

        Args:
            policy: Policy model instance

        Returns:
            dict: Complete report data
        """
        from ..models import Feedback, Topic, TimeSeriesData, ImpactScore

        # Get impact score
        try:
            impact_score = policy.impact_score
        except ImpactScore.DoesNotExist:
            impact_score = ImpactCalculator.update_impact_score(policy)

        # Get all feedback
        feedbacks = Feedback.objects.filter(policy=policy)

        # Calculate statistics
        total_feedback = feedbacks.count()
        avg_rating = sum(f.rating for f in feedbacks) / total_feedback if total_feedback > 0 else 0

        # Sentiment distribution
        sentiment_dist = {
            'positive': feedbacks.filter(sentiment_label='positive').count(),
            'negative': feedbacks.filter(sentiment_label='negative').count(),
            'neutral': feedbacks.filter(sentiment_label='neutral').count()
        }

        # Get topics
        topics = list(Topic.objects.filter(policy=policy)[:5])

        # Trend analysis
        time_series = TimeSeriesData.objects.filter(policy=policy).order_by('-date')[:10]
        recent_scores = [ts.impact_score for ts in time_series if ts.impact_score > 0]

        if len(recent_scores) >= 3:
            # Simple trend detection
            if recent_scores[0] > recent_scores[-1] + 5:
                trend = 'improving'
                trend_desc = "Policy impact has shown positive improvement in recent periods."
            elif recent_scores[0] < recent_scores[-1] - 5:
                trend = 'declining'
                trend_desc = "Policy impact has declined in recent periods and requires attention."
            else:
                trend = 'stable'
                trend_desc = "Policy impact has remained relatively stable over recent periods."
        else:
            trend = 'insufficient_data'
            trend_desc = "Insufficient data for trend analysis."

        # Identify strengths and concerns based on topics
        strengths = []
        concerns = []

        for topic in topics:
            if topic.associated_sentiment > 0.2:
                strengths.append({
                    'topic': topic.topic_name,
                    'sentiment': round(topic.associated_sentiment, 2),
                    'mentions': topic.mention_count
                })
            elif topic.associated_sentiment < -0.2:
                concerns.append({
                    'topic': topic.topic_name,
                    'sentiment': round(topic.associated_sentiment, 2),
                    'mentions': topic.mention_count
                })

        # Get percentile rank
        all_scores = ImpactCalculator.get_all_policy_scores()
        if all_scores.count() > 0:
            ranked = sorted(all_scores, key=lambda x: x.overall_impact_score)
            position = next((i for i, x in enumerate(ranked) if x.policy_id == policy.id), 0)
            percentile = ((position + 1) / len(ranked)) * 100
        else:
            percentile = 50

        # Generate recommendations
        recommendations = ReportGenerator._generate_recommendations(
            impact_score, sentiment_dist, total_feedback, trend
        )

        return {
            'policy_info': {
                'title': policy.title,
                'category': policy.category,
                'status': policy.status,
                'implementation_date': policy.implementation_date.strftime('%Y-%m-%d'),
                'objectives': policy.objectives,
                'description': policy.description
            },
            'impact_summary': {
                'score': impact_score.overall_impact_score,
                'rating': impact_score.get_rating_display(),
                'percentile_rank': round(percentile, 1),
                'average_rating': round(avg_rating, 2)
            },
            'feedback_summary': {
                'total': total_feedback,
                'avg_rating': round(avg_rating, 2),
                'sentiment_distribution': sentiment_dist,
                'positive_percentage': round(impact_score.positive_percentage, 1),
                'negative_percentage': round(impact_score.negative_percentage, 1)
            },
            'key_strengths': strengths[:3],
            'key_concerns': concerns[:3],
            'top_topics': [
                {'name': t.topic_name, 'count': t.mention_count, 'sentiment': round(t.associated_sentiment, 2)}
                for t in topics[:5]
            ],
            'trend_analysis': {
                'status': trend,
                'description': trend_desc,
                'recent_scores': recent_scores[:5]
            },
            'recommendations': recommendations,
            'comparison': {
                'percentile_better_than': round(100 - percentile, 1),
                'total_policies_compared': all_scores.count()
            },
            'generated_at': timezone.now().strftime('%Y-%m-%d %H:%M:%S')
        }

    @staticmethod
    def _generate_recommendations(impact_score, sentiment_dist, total_feedback, trend):
        """Generate actionable recommendations based on data."""
        recommendations = []

        # Impact score based recommendations
        if impact_score.overall_impact_score < 30:
            recommendations.append({
                'priority': 'Critical',
                'category': 'Overall Performance',
                'action': 'Major policy reform required. Impact score is critically low.',
                'details': 'Consider comprehensive policy review and restructuring.'
            })
        elif impact_score.overall_impact_score < 50:
            recommendations.append({
                'priority': 'High',
                'category': 'Overall Performance',
                'action': 'Significant improvements needed.',
                'details': 'Policy is underperforming. Review implementation and address key concerns.'
            })
        elif impact_score.overall_impact_score < 70:
            recommendations.append({
                'priority': 'Medium',
                'category': 'Overall Performance',
                'action': 'Continue monitoring and incremental improvements.',
                'details': 'Policy is performing adequately but has room for improvement.'
            })
        else:
            recommendations.append({
                'priority': 'Low',
                'category': 'Overall Performance',
                'action': 'Maintain current performance.',
                'details': 'Policy is performing well. Document best practices.'
            })

        # Sentiment based recommendations
        if sentiment_dist.get('negative', 0) > sentiment_dist.get('positive', 0):
            recommendations.append({
                'priority': 'High',
                'category': 'Citizen Sentiment',
                'action': 'Address negative feedback promptly.',
                'details': f'Negative feedback ({sentiment_dist["negative"]}) exceeds positive. Identify and resolve pain points.'
            })

        # Engagement based recommendations
        if total_feedback < 10:
            recommendations.append({
                'priority': 'Medium',
                'category': 'Citizen Engagement',
                'action': 'Increase citizen engagement efforts.',
                'details': 'Low feedback count suggests limited citizen awareness. Consider outreach campaigns.'
            })

        # Trend based recommendations
        if trend == 'declining':
            recommendations.append({
                'priority': 'High',
                'category': 'Trend Alert',
                'action': 'Investigate recent decline in performance.',
                'details': 'Policy impact has been declining. Review recent changes and external factors.'
            })
        elif trend == 'improving':
            recommendations.append({
                'priority': 'Low',
                'category': 'Positive Trend',
                'action': 'Document success factors.',
                'details': 'Policy is improving. Identify what is working well and replicate in other areas.'
            })

        return recommendations

    @staticmethod
    def generate_summary(report_data):
        """
        Generate a brief executive summary for the report.

        Args:
            report_data (dict): Report data dictionary

        Returns:
            str: Executive summary
        """
        policy_title = report_data['policy_info']['title']
        score = report_data['impact_summary']['score']
        rating = report_data['impact_summary']['rating']
        total_feedback = report_data['feedback_summary']['total']

        summary = f"""Policy: {policy_title}

Overall Impact Score: {score}/100 - {rating.upper()}
Total Feedback Collected: {total_feedback}

Key Findings:
"""
        if report_data['key_strengths']:
            summary += f"- Strengths: {', '.join([s['topic'] for s in report_data['key_strengths']])}\n"
        else:
            summary += "- No significant strengths identified yet.\n"

        if report_data['key_concerns']:
            summary += f"- Concerns: {', '.join([c['topic'] for c in report_data['key_concerns']])}\n"
        else:
            summary += "- No major concerns identified.\n"

        summary += f"\nTrend: {report_data['trend_analysis']['status'].upper()}"
        summary += f"\n{report_data['trend_analysis']['description']}"

        return summary

    @staticmethod
    def create_report(policy):
        """
        Create and save a report for the policy.

        Args:
            policy: Policy model instance

        Returns:
            Report: Created Report instance
        """
        from ..models import Report

        report_data = ReportGenerator.generate_report_data(policy)
        summary = ReportGenerator.generate_summary(report_data)

        report = Report.objects.create(
            policy=policy,
            report_data=report_data,
            summary=summary
        )

        return report
