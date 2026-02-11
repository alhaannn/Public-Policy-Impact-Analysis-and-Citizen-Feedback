"""
Management command to load demo data for the Policy Impact Analysis Platform.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta
import random

from policies.models import Policy, Feedback, ImpactScore, Topic, TimeSeriesData
from policies.utils.sentiment_analyzer import SentimentAnalyzer
from policies.utils.topic_extractor import TopicExtractor
from policies.utils.impact_calculator import ImpactCalculator
from policies.utils.time_series_aggregator import TimeSeriesAggregator


class Command(BaseCommand):
    help = 'Load demo data for testing the platform'

    def handle(self, *args, **options):
        self.stdout.write('Loading demo data...')

        # Clear existing data
        self.stdout.write('Clearing existing data...')
        Feedback.objects.all().delete()
        TimeSeriesData.objects.all().delete()
        Topic.objects.all().delete()
        ImpactScore.objects.all().delete()
        Policy.objects.all().delete()

        # Demo Policies
        policies_data = [
            {
                'title': 'Free Public Transportation Initiative',
                'description': 'Providing free public transportation to all citizens within city limits to reduce traffic congestion and pollution.',
                'category': 'Transportation',
                'status': 'Active',
                'objectives': 'Reduce traffic congestion by 30%, Lower carbon emissions, Improve accessibility for low-income citizens',
                'implementation_date': '2024-01-15'
            },
            {
                'title': 'Digital Education Enhancement Program',
                'description': 'Modernizing schools with digital tools, providing tablets to students, and training teachers in online education methods.',
                'category': 'Education',
                'status': 'Active',
                'objectives': 'Equip all schools with high-speed internet, Provide digital devices to students, Train teachers in digital literacy',
                'implementation_date': '2024-02-01'
            },
            {
                'title': 'Community Healthcare Centers Expansion',
                'description': 'Building new healthcare centers in underserved areas and expanding services at existing facilities.',
                'category': 'Healthcare',
                'status': 'Active',
                'objectives': 'Increase healthcare access by 50%, Reduce wait times, Provide preventive care services',
                'implementation_date': '2023-11-01'
            },
            {
                'title': 'Green City Renewable Energy Project',
                'description': 'Installing solar panels on public buildings and developing wind energy farms to power the city with renewable sources.',
                'category': 'Environment',
                'status': 'Active',
                'objectives': 'Generate 40% of city energy from renewables, Reduce carbon footprint, Create green jobs',
                'implementation_date': '2024-03-01'
            },
            {
                'title': 'Neighborhood Safety Improvement Program',
                'description': 'Increasing street lighting, installing security cameras, and improving police presence in high-crime areas.',
                'category': 'Public Safety',
                'status': 'Active',
                'objectives': 'Reduce crime rate by 25%, Improve street safety, Enhance emergency response times',
                'implementation_date': '2023-12-01'
            },
            {
                'title': 'Small Business Support Initiative',
                'description': 'Providing grants, low-interest loans, and business mentoring to small businesses and startups.',
                'category': 'Economy',
                'status': 'Completed',
                'objectives': 'Support 500 small businesses, Create 2000 new jobs, Boost local economy',
                'implementation_date': '2023-06-01'
            },
            {
                'title': 'Public Park Restoration Project',
                'description': 'Renovating and upgrading public parks with new playgrounds, walking trails, and recreational facilities.',
                'category': 'Infrastructure',
                'status': 'Active',
                'objectives': 'Renovate 10 parks, Increase green spaces, Promote healthy lifestyles',
                'implementation_date': '2024-01-01'
            },
            {
                'title': 'Affordable Housing Development Plan',
                'description': 'Building affordable housing units for low and middle-income families across the city.',
                'category': 'Social Welfare',
                'status': 'Pending',
                'objectives': 'Build 1000 affordable units, Reduce housing costs, Provide home ownership assistance',
                'implementation_date': '2024-06-01'
            },
            {
                'title': 'Water Quality Improvement Initiative',
                'description': 'Upgrading water treatment facilities and ensuring clean drinking water for all communities.',
                'category': 'Environment',
                'status': 'Active',
                'objectives': 'Improve water quality standards, Upgrade treatment plants, Ensure clean water access',
                'implementation_date': '2023-10-01'
            },
            {
                'title': 'Youth Employment and Skills Program',
                'description': 'Creating job opportunities and vocational training programs for young adults aged 18-30.',
                'category': 'Economy',
                'status': 'Active',
                'objectives': 'Create 5000 youth jobs, Provide vocational training, Reduce youth unemployment',
                'implementation_date': '2024-04-01'
            }
        ]

        # Create policies
        self.stdout.write('Creating policies...')
        created_policies = []
        for policy_data in policies_data:
            policy = Policy.objects.create(**policy_data)
            created_policies.append(policy)
            self.stdout.write(f'  - Created policy: {policy.title}')

        # Demo Feedback Data
        feedback_templates = [
            # Positive feedbacks
            {'text': 'This policy has been extremely effective and helpful. I am very satisfied with the results.', 'rating': 5},
            {'text': 'Great improvement! The quality of service has increased significantly. Well done!', 'rating': 5},
            {'text': 'Excellent initiative. This has really made a positive difference in our community.', 'rating': 5},
            {'text': 'Very effective implementation. The results are clear and positive.', 'rating': 4},
            {'text': 'Good progress overall. I appreciate the effort and the positive impact.', 'rating': 4},
            {'text': 'This is working well. I am happy with the changes and improvements.', 'rating': 4},
            {'text': 'Positive experience so far. Keep up the good work!', 'rating': 4},
            {'text': 'Helpful and beneficial. This addresses real needs effectively.', 'rating': 4},
            {'text': 'Impressive results. The impact is visible and appreciated.', 'rating': 5},
            {'text': 'Wonderful initiative that truly benefits the community.', 'rating': 5},
            {'text': 'Outstanding work on this policy. The results speak for themselves.', 'rating': 5},
            {'text': 'Fantastic improvement! I am very pleased with the outcomes.', 'rating': 5},

            # Negative feedbacks
            {'text': 'This policy is terrible and ineffective. Very disappointed with the results.', 'rating': 1},
            {'text': 'Poor implementation. The results are not good at all. Needs major improvement.', 'rating': 2},
            {'text': 'This is not working. I am frustrated and unhappy with the situation.', 'rating': 1},
            {'text': 'Worst policy ever. It has caused more problems than it solved.', 'rating': 1},
            {'text': 'Very poor quality and ineffective. This needs to be fixed urgently.', 'rating': 2},
            {'text': 'I am not satisfied at all. The results are disappointing and concerning.', 'rating': 2},
            {'text': 'This has been a failure. The impact is negative and worrying.', 'rating': 1},
            {'text': 'Terrible experience. I am angry about the poor implementation.', 'rating': 1},
            {'text': 'Not working at all. This policy has been ineffective and harmful.', 'rating': 2},
            {'text': 'Waste of resources. The results are very poor and disappointing.', 'rating': 1},
            {'text': 'Horrible execution. This has made things worse instead of better.', 'rating': 2},
            {'text': 'I am very upset. This policy has failed to deliver on its promises.', 'rating': 1},

            # Neutral feedbacks
            {'text': 'The policy is okay. It has some good points and some areas that need work.', 'rating': 3},
            {'text': 'Mixed results so far. Some things are working, others are not.', 'rating': 3},
            {'text': 'Average implementation. There is room for improvement.', 'rating': 3},
            {'text': 'It is working reasonably well. Not great, not terrible.', 'rating': 3},
            {'text': 'The results are moderate. I see both positive and negative aspects.', 'rating': 3},
            {'text': 'Fair progress. More work needs to be done to achieve the goals.', 'rating': 3},
            {'text': 'Somewhat effective but could be better. There is room for improvement.', 'rating': 3},
            {'text': 'The policy is acceptable. Not outstanding, but not bad either.', 'rating': 3},
            {'text': 'Results are mixed. Some positive impact, some areas need attention.', 'rating': 3},
            {'text': 'It is fine. The policy is working as expected, nothing extraordinary.', 'rating': 3}
        ]

        feedback_types = ['Survey', 'Forum', 'Grievance']
        citizens = [
            'John Smith', 'Emily Johnson', 'Michael Brown', 'Sarah Davis', 'David Wilson',
            'Jessica Martinez', 'Christopher Garcia', 'Amanda Rodriguez', 'Daniel Lee',
            'Ashley Taylor', 'Matthew Thomas', 'Stephanie White', 'Joshua Harris',
            'Nicole Martin', 'Andrew Thompson', 'Michelle Garcia', 'Kevin Martinez',
            'Laura Robinson', 'Brian Clark', 'Elizabeth Lewis'
        ]

        locations = [
            'Downtown', 'Westside', 'Eastside', 'North District', 'South District',
            'Central City', 'Suburb Area', 'Riverside', 'Hilltop', 'Lakeside'
        ]

        # Create feedback for each policy
        self.stdout.write('Creating feedback...')
        for policy in created_policies:
            # Determine feedback count (5-15 per policy)
            feedback_count = random.randint(5, 15)

            for _ in range(feedback_count):
                # Select random feedback template
                template = random.choice(feedback_templates)

                # Vary the date (last 60 days)
                days_ago = random.randint(0, 60)
                submission_date = timezone.now() - timedelta(days=days_ago)

                # Create feedback
                feedback = Feedback.objects.create(
                    policy=policy,
                    citizen_name=random.choice(citizens),
                    email=f'{random.choice(citizens).lower().replace(" ", ".")}@example.com',
                    feedback_text=template['text'],
                    rating=template['rating'],
                    feedback_type=random.choice(feedback_types),
                    submission_date=submission_date,
                    location=random.choice(locations)
                )

                # Analyze sentiment
                sentiment_result = SentimentAnalyzer.analyze_sentiment(feedback.feedback_text)
                feedback.sentiment_score = sentiment_result['score']
                feedback.sentiment_label = sentiment_result['sentiment']

                # Extract topics
                extracted_topics = TopicExtractor.extract_topics(feedback.feedback_text)
                feedback.topics = extracted_topics
                feedback.save()

            self.stdout.write(f'  - Created {feedback_count} feedback for "{policy.title}"')

            # Create impact score
            ImpactCalculator.update_impact_score(policy)

            # Create topics
            feedbacks = Feedback.objects.filter(policy=policy)
            all_topics = {}

            for fb in feedbacks:
                extracted = fb.topics
                for topic_name, topic_data in extracted.items():
                    if topic_name not in all_topics:
                        all_topics[topic_name] = {
                            'count': 0,
                            'keywords': set(),
                            'sentiments': []
                        }

                    all_topics[topic_name]['count'] += topic_data.get('mentions', 1)
                    all_topics[topic_name]['keywords'].update(topic_data.get('keywords', []))
                    all_topics[topic_name]['sentiments'].append(fb.sentiment_score)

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

            # Create time series data
            TimeSeriesAggregator.aggregate_daily_data(policy, days=60)

        self.stdout.write(self.style.SUCCESS('Demo data loaded successfully!'))
        self.stdout.write(f'Created {len(created_policies)} policies')
        self.stdout.write(f'Total feedback: {Feedback.objects.count()}')
        self.stdout.write(f'Total topics: {Topic.objects.count()}')
        self.stdout.write(f'Total time series data points: {TimeSeriesData.objects.count()}')
