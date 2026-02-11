from django.db import models
from django.utils import timezone
import json


class Policy(models.Model):
    """Model for managing public policy data."""

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Completed', 'Completed'),
        ('Pending', 'Pending'),
    ]

    CATEGORY_CHOICES = [
        ('Education', 'Education'),
        ('Healthcare', 'Healthcare'),
        ('Transportation', 'Transportation'),
        ('Environment', 'Environment'),
        ('Public Safety', 'Public Safety'),
        ('Economy', 'Economy'),
        ('Social Welfare', 'Social Welfare'),
        ('Infrastructure', 'Infrastructure'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    implementation_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    objectives = models.TextField(help_text="Key objectives of this policy")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-implementation_date']

    def __str__(self):
        return self.title

    def get_feedback_count(self):
        return self.feedback_set.count()

    def get_average_rating(self):
        feedbacks = self.feedback_set.all()
        if feedbacks:
            return sum(f.rating for f in feedbacks) / len(feedbacks)
        return 0


class Feedback(models.Model):
    """Model for collecting citizen feedback on policies."""

    FEEDBACK_TYPE_CHOICES = [
        ('Survey', 'Survey'),
        ('Forum', 'Forum'),
        ('Grievance', 'Grievance'),
    ]

    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='feedback_set')
    citizen_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    feedback_text = models.TextField()
    rating = models.IntegerField(help_text="Rating from 1 to 5")
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_TYPE_CHOICES, default='Survey')
    submission_date = models.DateTimeField(default=timezone.now)
    location = models.CharField(max_length=100, blank=True, null=True)
    sentiment_score = models.FloatField(default=0, help_text="Sentiment score from -1 to 1")
    sentiment_label = models.CharField(max_length=20, default='neutral')
    topics = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['-submission_date']

    def __str__(self):
        return f"{self.citizen_name} - {self.policy.title}"


class ImpactScore(models.Model):
    """Model for storing policy impact scores."""

    policy = models.OneToOneField(Policy, on_delete=models.CASCADE, related_name='impact_score')
    overall_impact_score = models.FloatField(default=0, help_text="Overall impact score from 0 to 100")
    sentiment_distribution = models.JSONField(default=dict)
    average_rating = models.FloatField(default=0)
    total_feedback_count = models.IntegerField(default=0)
    positive_percentage = models.FloatField(default=0)
    negative_percentage = models.FloatField(default=0)
    neutral_percentage = models.FloatField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Impact Score"
        verbose_name_plural = "Impact Scores"

    def __str__(self):
        return f"{self.policy.title} - Score: {self.overall_impact_score:.1f}"

    def get_rating_display(self):
        if self.overall_impact_score >= 70:
            return "Excellent"
        elif self.overall_impact_score >= 50:
            return "Good"
        elif self.overall_impact_score >= 30:
            return "Fair"
        else:
            return "Poor"


class Topic(models.Model):
    """Model for storing extracted topics from feedback."""

    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='topics')
    topic_name = models.CharField(max_length=100)
    keyword = models.CharField(max_length=100, help_text="Main keyword for this topic")
    mention_count = models.IntegerField(default=0)
    associated_sentiment = models.FloatField(default=0, help_text="Average sentiment for this topic")

    class Meta:
        ordering = ['-mention_count']
        verbose_name = "Topic"
        verbose_name_plural = "Topics"

    def __str__(self):
        return f"{self.topic_name} ({self.mention_count} mentions)"


class TimeSeriesData(models.Model):
    """Model for storing time-series data for trend analysis."""

    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='time_series_data')
    date = models.DateField()
    avg_sentiment = models.FloatField(default=0)
    avg_rating = models.FloatField(default=0)
    feedback_count = models.IntegerField(default=0)
    impact_score = models.FloatField(default=0)

    class Meta:
        ordering = ['-date']
        unique_together = ['policy', 'date']
        verbose_name = "Time Series Data"
        verbose_name_plural = "Time Series Data"

    def __str__(self):
        return f"{self.policy.title} - {self.date}"


class Report(models.Model):
    """Model for storing generated policy evaluation reports."""

    policy = models.ForeignKey(Policy, on_delete=models.CASCADE, related_name='reports')
    generated_at = models.DateTimeField(auto_now_add=True)
    report_data = models.JSONField(default=dict)
    summary = models.TextField()

    class Meta:
        ordering = ['-generated_at']
        verbose_name = "Report"
        verbose_name_plural = "Reports"

    def __str__(self):
        return f"Report for {self.policy.title} - {self.generated_at.strftime('%Y-%m-%d')}"
