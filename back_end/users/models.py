from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.EmailField(unique=True)
    age = models.IntegerField(null=True, blank=True)
    location = models.CharField(max_length=100, null=True, blank=True)
    interests = models.TextField(null=True, blank=True)
    completed_questionnaire = models.BooleanField(default=False)
    
    # Profile status management
    bio = models.TextField(null=True, blank=True, max_length=500)
    profile_image = models.URLField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('active', 'Active'),
        ('away', 'Away'),
        ('busy', 'Busy'),
        ('offline', 'Offline')
    ], default='active')
    status_message = models.CharField(max_length=100, null=True, blank=True)
    is_profile_public = models.BooleanField(default=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

class QuestionnaireQuestion(models.Model):
    question_text = models.CharField(max_length=300)
    question_type = models.CharField(max_length=20, choices=[
        ('multiple_choice', 'Multiple Choice'),
        ('rating', 'Rating'),
        ('text', 'Text'),
        ('checkbox', 'Checkbox')
    ])
    options = models.JSONField(null=True, blank=True)
    order = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['order']

class QuestionnaireAnswer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(QuestionnaireQuestion, on_delete=models.CASCADE)
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'question']

class UserActivityInteraction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    activity = models.ForeignKey('activities.Activity', on_delete=models.CASCADE)
    interaction_type = models.CharField(max_length=20, choices=[
        ('viewed', 'Viewed'),
        ('liked', 'Liked'),
        ('bookmarked', 'Bookmarked'),
        ('shared', 'Shared')
    ])
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'activity', 'interaction_type']
