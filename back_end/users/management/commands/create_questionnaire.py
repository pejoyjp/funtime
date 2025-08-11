from django.core.management.base import BaseCommand
from users.models import QuestionnaireQuestion

class Command(BaseCommand):
    help = 'Create sample questionnaire questions for user preferences'

    def handle(self, *args, **options):
        # Clear existing questions
        QuestionnaireQuestion.objects.all().delete()
        
        questions = [
            {
                'question_text': 'What types of activities do you enjoy most?',
                'question_type': 'checkbox',
                'options': [
                    'Outdoor Adventures',
                    'Sports & Fitness',
                    'Entertainment & Games',
                    'Arts & Culture',
                    'Food & Dining',
                    'Learning & Education',
                    'Social Activities',
                    'Relaxation & Wellness'
                ],
                'order': 1
            },
            {
                'question_text': 'How active do you prefer your leisure activities to be?',
                'question_type': 'multiple_choice',
                'options': [
                    'Very Active (Sports, outdoor adventures)',
                    'Moderately Active (Walking, light sports)',
                    'Somewhat Active (Casual activities)',
                    'Low Activity (Relaxed, stationary activities)'
                ],
                'order': 2
            },
            {
                'question_text': 'What is your preferred group size for activities?',
                'question_type': 'multiple_choice',
                'options': [
                    'Solo activities',
                    'Small groups (2-4 people)',
                    'Medium groups (5-10 people)',
                    'Large groups (10+ people)',
                    'No preference'
                ],
                'order': 3
            },
            {
                'question_text': 'How much are you typically willing to spend on a leisure activity?',
                'question_type': 'multiple_choice',
                'options': [
                    'Free or very low cost (£0-5)',
                    'Budget-friendly (£5-15)',
                    'Moderate spending (£15-30)',
                    'Higher budget (£30-50)',
                    'Premium experiences (£50+)'
                ],
                'order': 4
            },
            {
                'question_text': 'What time of day do you prefer for activities?',
                'question_type': 'checkbox',
                'options': [
                    'Early Morning (6AM-9AM)',
                    'Morning (9AM-12PM)',
                    'Afternoon (12PM-5PM)',
                    'Evening (5PM-8PM)',
                    'Night (8PM-11PM)',
                    'No preference'
                ],
                'order': 5
            },
            {
                'question_text': 'Which specific activity types interest you most?',
                'question_type': 'checkbox',
                'options': [
                    'Escape Games',
                    'Sports Complexes',
                    'Game & Entertainment Centers',
                    'Movie Theaters',
                    'Miniature Golf',
                    'Climbing & Bouldering',
                    'Trampolines & Jumping',
                    'Go-Karting',
                    'Paintball & Laser Tag',
                    'Arts & Crafts',
                    'Farm Parks & Outdoor',
                    'Bowling',
                    'Museums & Cultural Sites'
                ],
                'order': 6
            },
            {
                'question_text': 'How do you usually discover new activities?',
                'question_type': 'checkbox',
                'options': [
                    'Online recommendations',
                    'Friends and family suggestions',
                    'Social media',
                    'Local events and advertisements',
                    'Review websites',
                    'Spontaneous discovery'
                ],
                'order': 7
            },
            {
                'question_text': 'What factors are most important to you when choosing an activity?',
                'question_type': 'checkbox',
                'options': [
                    'Price/value for money',
                    'Location/convenience',
                    'Reviews and ratings',
                    'Uniqueness of experience',
                    'Social aspect',
                    'Learning something new',
                    'Physical challenge',
                    'Relaxation and stress relief'
                ],
                'order': 8
            },
            {
                'question_text': 'How often do you try new leisure activities?',
                'question_type': 'multiple_choice',
                'options': [
                    'Weekly',
                    'Monthly',
                    'Every few months',
                    'A few times a year',
                    'Rarely'
                ],
                'order': 9
            },
            {
                'question_text': 'Any specific interests or hobbies you\'d like to explore more?',
                'question_type': 'text',
                'options': None,
                'order': 10
            }
        ]
        
        for question_data in questions:
            QuestionnaireQuestion.objects.create(**question_data)
            self.stdout.write(
                self.style.SUCCESS(f'Created question: {question_data["question_text"][:50]}...')
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {len(questions)} questionnaire questions')
        )