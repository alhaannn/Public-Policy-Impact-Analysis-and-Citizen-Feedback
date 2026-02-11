"""
Views for Policy Platform - Main application views.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.http import JsonResponse
from .models import Policy, Feedback, ImpactScore, Topic, TimeSeriesData, Report
from .forms import PolicyForm, FeedbackForm, PolicySearchForm
from .utils.sentiment_analyzer import SentimentAnalyzer
from .utils.topic_extractor import TopicExtractor
from .utils.impact_calculator import ImpactCalculator
from .utils.report_generator import ReportGenerator
from .utils.time_series_aggregator import TimeSeriesAggregator
import json


def home(request):
    """Home page with overview and statistics."""
    total_policies = Policy.objects.count()
    total_feedback = Feedback.objects.count()
    avg_impact_score = ImpactCalculator.get_all_policy_scores().aggregate(
        avg=Avg('overall_impact_score')
    )['avg'] or 0

    # Recent policies
    recent_policies = Policy.objects.order_by('-created_at')[:5]

    context = {
        'total_policies': total_policies,
        'total_feedback': total_feedback,
        'avg_impact_score': round(avg_impact_score, 1),
        'recent_policies': recent_policies
    }
    return render(request, 'home.html', context)


def policy_list(request):
    """List all policies with search and filter."""
    policies = Policy.objects.all()

    # Search and filter
    search_form = PolicySearchForm(request.GET or None)

    if search_form.is_valid():
        search = search_form.cleaned_data.get('search')
        category = search_form.cleaned_data.get('category')
        status = search_form.cleaned_data.get('status')
        sort_by = search_form.cleaned_data.get('sort_by')

        if search:
            policies = policies.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search) |
                Q(objectives__icontains=search)
            )

        if category:
            policies = policies.filter(category=category)

        if status:
            policies = policies.filter(status=status)

        if sort_by:
            policies = policies.order_by(sort_by)

    # Annotate with feedback counts and ratings
    policies = policies.annotate(
        feedback_count=Count('feedback_set')
    )

    context = {
        'policies': policies,
        'search_form': search_form
    }
    return render(request, 'policies/list.html', context)


def policy_detail(request, policy_id):
    """Policy detail page with feedback form."""
    policy = get_object_or_404(Policy, id=policy_id)

    # Get or create impact score
    try:
        impact_score = policy.impact_score
    except ImpactScore.DoesNotExist:
        impact_score = ImpactCalculator.update_impact_score(policy)

    # Get feedback
    feedbacks = Feedback.objects.filter(policy=policy)[:10]

    # Get topics
    topics = Topic.objects.filter(policy=policy)[:10]

    # Handle feedback submission
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.policy = policy

            # Analyze sentiment
            sentiment_result = SentimentAnalyzer.analyze_sentiment(feedback.feedback_text)
            feedback.sentiment_score = sentiment_result['score']
            feedback.sentiment_label = sentiment_result['sentiment']

            # Extract topics
            extracted_topics = TopicExtractor.extract_topics(feedback.feedback_text)
            feedback.topics = extracted_topics

            feedback.save()

            # Update impact score
            ImpactCalculator.update_impact_score(policy)

            # Update topics
            _update_policy_topics(policy)

            # Add to time series
            TimeSeriesAggregator.aggregate_daily_data(policy, days=30)

            messages.success(request, 'Thank you for your feedback!')
            return redirect('policies:policy_detail', policy_id=policy.id)
    else:
        form = FeedbackForm()

    context = {
        'policy': policy,
        'impact_score': impact_score,
        'feedbacks': feedbacks,
        'topics': topics,
        'form': form
    }
    return render(request, 'policies/detail.html', context)


def policy_create(request):
    """Create a new policy."""
    if request.method == 'POST':
        form = PolicyForm(request.POST)
        if form.is_valid():
            policy = form.save()
            # Create initial impact score
            ImpactCalculator.update_impact_score(policy)
            messages.success(request, f'Policy "{policy.title}" created successfully!')
            return redirect('policies:policy_detail', policy_id=policy.id)
    else:
        form = PolicyForm()

    context = {'form': form, 'action': 'Create'}
    return render(request, 'policies/form.html', context)


def policy_edit(request, policy_id):
    """Edit an existing policy."""
    policy = get_object_or_404(Policy, id=policy_id)

    if request.method == 'POST':
        form = PolicyForm(request.POST, instance=policy)
        if form.is_valid():
            form.save()
            messages.success(request, f'Policy "{policy.title}" updated successfully!')
            return redirect('policies:policy_detail', policy_id=policy.id)
    else:
        form = PolicyForm(instance=policy)

    context = {'form': form, 'policy': policy, 'action': 'Edit'}
    return render(request, 'policies/form.html', context)


def policy_delete(request, policy_id):
    """Delete a policy."""
    policy = get_object_or_404(Policy, id=policy_id)

    if request.method == 'POST':
        policy.delete()
        messages.success(request, f'Policy "{policy.title}" deleted successfully!')
        return redirect('policies:policy_list')

    context = {'policy': policy}
    return render(request, 'policies/confirm_delete.html', context)


def feedback_list(request, policy_id):
    """List all feedback for a policy."""
    policy = get_object_or_404(Policy, id=policy_id)
    feedbacks = Feedback.objects.filter(policy=policy).order_by('-submission_date')

    # Filter by sentiment
    sentiment_filter = request.GET.get('sentiment')
    if sentiment_filter:
        feedbacks = feedbacks.filter(sentiment_label=sentiment_filter)

    context = {
        'policy': policy,
        'feedbacks': feedbacks,
        'sentiment_filter': sentiment_filter
    }
    return render(request, 'feedback/list.html', context)


def dashboard_main(request):
    """Main analytics dashboard."""
    # Get all statistics
    total_policies = Policy.objects.count()
    total_feedback = Feedback.objects.count()

    # Get impact scores
    all_scores = ImpactCalculator.get_all_policy_scores()
    avg_impact = all_scores.aggregate(avg=Avg('overall_impact_score'))['avg'] or 0

    # Top and bottom policies
    top_policies = ImpactCalculator.get_top_policies(5)
    bottom_policies = ImpactCalculator.get_bottom_policies(5)

    # Category distribution
    category_data = {}
    for policy in Policy.objects.all():
        cat = policy.category
        if cat not in category_data:
            category_data[cat] = {'count': 0, 'policies': []}
        category_data[cat]['count'] += 1
        category_data[cat]['policies'].append(policy)

    # Sentiment distribution across all feedback
    all_feedback = Feedback.objects.all()
    sentiment_dist = {
        'positive': all_feedback.filter(sentiment_label='positive').count(),
        'negative': all_feedback.filter(sentiment_label='negative').count(),
        'neutral': all_feedback.filter(sentiment_label='neutral').count()
    }

    # Recent feedback
    recent_feedback = Feedback.objects.order_by('-submission_date')[:5]

    context = {
        'total_policies': total_policies,
        'total_feedback': total_feedback,
        'avg_impact_score': round(avg_impact, 1),
        'top_policies': top_policies,
        'bottom_policies': bottom_policies,
        'category_data': category_data,
        'sentiment_dist': sentiment_dist,
        'recent_feedback': recent_feedback
    }
    return render(request, 'dashboard/main.html', context)


def policy_dashboard(request, policy_id):
    """Policy-specific dashboard."""
    policy = get_object_or_404(Policy, id=policy_id)

    # Get impact score
    try:
        impact_score = policy.impact_score
    except ImpactScore.DoesNotExist:
        impact_score = ImpactCalculator.update_impact_score(policy)

    # Get trend data
    trend_data = TimeSeriesAggregator.get_trend_data(policy, days=30)

    # Detect trend
    trend_analysis = TimeSeriesAggregator.detect_trend(policy, days=30)

    # Get topics
    topics = Topic.objects.filter(policy=policy)[:10]

    # Feedback by type
    feedback_by_type = Feedback.objects.filter(policy=policy).values('feedback_type').annotate(
        count=Count('id')
    )

    context = {
        'policy': policy,
        'impact_score': impact_score,
        'trend_data': json.dumps(trend_data),
        'trend_analysis': trend_analysis,
        'topics': topics,
        'feedback_by_type': list(feedback_by_type)
    }
    return render(request, 'dashboard/policy_dashboard.html', context)


def api_trend_data(request, policy_id):
    """API endpoint for trend chart data."""
    policy = get_object_or_404(Policy, id=policy_id)
    days = int(request.GET.get('days', 30))
    trend_data = TimeSeriesAggregator.get_trend_data(policy, days)
    return JsonResponse(trend_data)


def generate_report(request, policy_id):
    """Generate a policy evaluation report."""
    policy = get_object_or_404(Policy, id=policy_id)

    # Generate report
    report = ReportGenerator.create_report(policy)

    messages.success(request, 'Report generated successfully!')
    return redirect('policies:report_view', report_id=report.id)


def report_view(request, report_id):
    """View a generated report."""
    report = get_object_or_404(Report, id=report_id)

    context = {
        'report': report,
        'report_data': report.report_data
    }
    return render(request, 'policies/report.html', context)


def _update_policy_topics(policy):
    """Update topics for a policy based on all feedback."""
    # Clear existing topics
    Topic.objects.filter(policy=policy).delete()

    # Get all feedback
    feedbacks = Feedback.objects.filter(policy=policy)

    # Aggregate topics from all feedback
    all_topics = {}

    for feedback in feedbacks:
        extracted = feedback.topics
        for topic_name, topic_data in extracted.items():
            if topic_name not in all_topics:
                all_topics[topic_name] = {
                    'count': 0,
                    'keywords': set(),
                    'sentiments': []
                }

            all_topics[topic_name]['count'] += topic_data.get('mentions', 1)
            all_topics[topic_name]['keywords'].update(topic_data.get('keywords', []))
            all_topics[topic_name]['sentiments'].append(feedback.sentiment_score)

    # Create topic objects
    for topic_name, data in all_topics.items():
        avg_sentiment = sum(data['sentiments']) / len(data['sentiments']) if data['sentiments'] else 0
        keyword = list(data['keywords'])[0] if data['keywords'] else topic_name.lower()

        Topic.objects.create(
            policy=policy,
            topic_name=topic_name,
            keyword=keyword,
            mention_count=data['count'],
            associated_sentiment=round(avg_sentiment, 3)
        )
