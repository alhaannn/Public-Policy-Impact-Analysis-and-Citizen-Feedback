"""
Django Forms for Policy Platform.
"""

from django import forms
from .models import Policy, Feedback


class PolicyForm(forms.ModelForm):
    """Form for creating and editing policies."""

    class Meta:
        model = Policy
        fields = ['title', 'description', 'category', 'implementation_date', 'status', 'objectives']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter policy title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the policy'
            }),
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'implementation_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'objectives': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'List key objectives'
            })
        }


class FeedbackForm(forms.ModelForm):
    """Form for submitting citizen feedback."""

    class Meta:
        model = Feedback
        fields = ['citizen_name', 'email', 'feedback_text', 'rating', 'feedback_type', 'location']
        widgets = {
            'citizen_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your.email@example.com (optional)'
            }),
            'feedback_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Share your feedback about this policy...',
                'required': 'required'
            }),
            'rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'max': 5,
                'value': 3
            }),
            'feedback_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your location (city, region) - optional'
            })
        }
        labels = {
            'citizen_name': 'Name',
            'email': 'Email (Optional)',
            'feedback_text': 'Your Feedback',
            'rating': 'Rating (1-5)',
            'feedback_type': 'Feedback Type',
            'location': 'Location (Optional)'
        }


class PolicySearchForm(forms.Form):
    """Form for searching and filtering policies."""

    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search policies...'
        })
    )

    category = forms.ChoiceField(
        choices=[('', 'All Categories')] + Policy.CATEGORY_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    status = forms.ChoiceField(
        choices=[('', 'All Status')] + Policy.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    sort_by = forms.ChoiceField(
        choices=[
            ('', 'Sort by...'),
            ('title', 'Title (A-Z)'),
            ('-title', 'Title (Z-A)'),
            ('implementation_date', 'Implementation Date (Oldest)'),
            ('-implementation_date', 'Implementation Date (Newest)'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
