"""
URL configuration for policies app.
"""

from django.urls import path
from . import views

app_name = 'policies'

urlpatterns = [
    # Home
    path('', views.home, name='home'),

    # Policies
    path('policies/', views.policy_list, name='policy_list'),
    path('policies/create/', views.policy_create, name='policy_create'),
    path('policies/<int:policy_id>/', views.policy_detail, name='policy_detail'),
    path('policies/<int:policy_id>/edit/', views.policy_edit, name='policy_edit'),
    path('policies/<int:policy_id>/delete/', views.policy_delete, name='policy_delete'),
    path('policies/<int:policy_id>/feedback/', views.feedback_list, name='feedback_list'),
    path('policies/<int:policy_id>/dashboard/', views.policy_dashboard, name='policy_dashboard'),
    path('policies/<int:policy_id>/report/', views.generate_report, name='generate_report'),
    path('policies/<int:policy_id>/trends/api/', views.api_trend_data, name='api_trend_data'),

    # Reports
    path('reports/<int:report_id>/', views.report_view, name='report_view'),

    # Dashboard
    path('dashboard/', views.dashboard_main, name='dashboard'),
]
