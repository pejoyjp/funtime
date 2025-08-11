from rest_framework import serializers
from .models import User, QuestionnaireQuestion, QuestionnaireAnswer, UserActivityInteraction

class RegisterSerializer(serializers.ModelSerializer):
    username = serializers.CharField(required=True, help_text="Unique username")
    password = serializers.CharField(write_only=True, required=True, help_text="User password", style={'input_type': 'password'})
    email = serializers.EmailField(required=True, help_text="User email address")

    class Meta:
        model = User
        fields = ('username', 'password',  'email')

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email is already in use.")
        return value

    def create(self, validated_data):
        user = User(
            username=validated_data['username'],
            email=validated_data['email']
        )
        user.set_password(validated_data['password'])
        user.save()
        return user


class QuestionnaireQuestionSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(help_text="The question text")
    question_type = serializers.ChoiceField(
        choices=['multiple_choice', 'rating', 'text', 'checkbox'],
        help_text="Type of question"
    )
    options = serializers.JSONField(required=False, help_text="Available options for multiple choice questions")
    
    class Meta:
        model = QuestionnaireQuestion
        fields = ['id', 'question_text', 'question_type', 'options', 'order']


class QuestionnaireAnswerSerializer(serializers.ModelSerializer):
    question = QuestionnaireQuestionSerializer(read_only=True)
    
    class Meta:
        model = QuestionnaireAnswer
        fields = ['id', 'question', 'answer', 'created_at']

class UserProfileSerializer(serializers.ModelSerializer):
    bookmarked_activities = serializers.SerializerMethodField(help_text="List of bookmarked activities")
    liked_activities = serializers.SerializerMethodField(help_text="List of liked activities")
    age = serializers.IntegerField(required=False, help_text="User age")
    location = serializers.CharField(required=False, help_text="User location")
    interests = serializers.CharField(required=False, help_text="Comma-separated interests")
    bio = serializers.CharField(required=False, help_text="User biography (max 500 chars)")
    profile_image = serializers.URLField(required=False, help_text="Profile image URL")
    status = serializers.ChoiceField(
        choices=['active', 'away', 'busy', 'offline'],
        help_text="User status"
    )
    status_message = serializers.CharField(required=False, help_text="Custom status message")
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'age', 'location', 'interests', 
                 'bio', 'profile_image', 'status', 'status_message', 'is_profile_public',
                 'bookmarked_activities', 'liked_activities']
        read_only_fields = ['email', 'username']
    
    def get_bookmarked_activities(self, obj):
        bookmarked = UserActivityInteraction.objects.filter(
            user=obj,
            interaction_type='bookmarked'
        ).select_related('activity')
        return [{'id': b.activity.id, 'title': b.activity.title} for b in bookmarked]
    
    def get_liked_activities(self, obj):
        liked = UserActivityInteraction.objects.filter(
            user=obj,
            interaction_type='liked'
        ).select_related('activity')
        return [{'id': l.activity.id, 'title': l.activity.title} for l in liked]

class UserStatusSerializer(serializers.ModelSerializer):
    status = serializers.ChoiceField(
        choices=['active', 'away', 'busy', 'offline'],
        help_text="User online status"
    )
    status_message = serializers.CharField(
        required=False, 
        allow_blank=True,
        help_text="Optional custom status message"
    )
    
    class Meta:
        model = User
        fields = ['status', 'status_message']
