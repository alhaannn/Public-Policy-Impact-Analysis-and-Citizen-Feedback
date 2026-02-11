from django.contrib import admin
from .models import Policy, Feedback, ImpactScore, Topic, TimeSeriesData, Report


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'status', 'implementation_date', 'get_feedback_count', 'get_average_rating']
    list_filter = ['category', 'status', 'implementation_date']
    search_fields = ['title', 'description', 'objectives']
    date_hierarchy = 'implementation_date'
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['citizen_name', 'policy', 'rating', 'feedback_type', 'sentiment_label', 'sentiment_score', 'submission_date']
    list_filter = ['rating', 'feedback_type', 'sentiment_label', 'submission_date']
    search_fields = ['citizen_name', 'feedback_text', 'policy__title']
    date_hierarchy = 'submission_date'
    readonly_fields = ['submission_date', 'sentiment_score', 'sentiment_label']


@admin.register(ImpactScore)
class ImpactScoreAdmin(admin.ModelAdmin):
    list_display = ['policy', 'overall_impact_score', 'get_rating_display', 'positive_percentage', 'negative_percentage', 'total_feedback_count', 'last_updated']
    list_filter = ['last_updated']
    search_fields = ['policy__title']
    readonly_fields = ['policy', 'overall_impact_score', 'sentiment_distribution', 'average_rating',
                      'total_feedback_count', 'positive_percentage', 'negative_percentage',
                      'neutral_percentage', 'last_updated']


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ['policy', 'topic_name', 'keyword', 'mention_count', 'associated_sentiment']
    list_filter = ['topic_name', 'policy__category']
    search_fields = ['topic_name', 'keyword', 'policy__title']


@admin.register(TimeSeriesData)
class TimeSeriesDataAdmin(admin.ModelAdmin):
    list_display = ['policy', 'date', 'avg_sentiment', 'avg_rating', 'feedback_count', 'impact_score']
    list_filter = ['date', 'policy__category']
    date_hierarchy = 'date'


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['policy', 'generated_at', 'summary']
    list_filter = ['generated_at']
    search_fields = ['policy__title', 'summary']
    readonly_fields = ['generated_at']
