from rest_framework import serializers
from .models import Activity, Comment

class CommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True, help_text="Comment author username")
    replies = serializers.SerializerMethodField(help_text="Nested replies to this comment")
    content = serializers.CharField(help_text="Comment content")
    parent = serializers.PrimaryKeyRelatedField(
        queryset=Comment.objects.all(), 
        required=False, 
        allow_null=True,
        help_text="Parent comment ID for nested replies"
    )
    
    class Meta:
        model = Comment
        fields = ['id', 'content', 'user', 'created_at', 'updated_at', 'parent', 'replies']
        read_only_fields = ['user', 'created_at', 'updated_at']
    
    def get_replies(self, obj):
        replies = obj.replies.all()
        return CommentSerializer(replies, many=True).data

class ActivitySerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True, help_text="Activity comments")
    comments_count = serializers.SerializerMethodField(help_text="Total number of comments")
    rating = serializers.DecimalField(max_digits=3, decimal_places=1, help_text="Activity rating (0.0-5.0)")
    title = serializers.CharField(help_text="Activity title")
    activity_type = serializers.CharField(help_text="Activity categories separated by •")
    location = serializers.CharField(help_text="Activity location address")
    price = serializers.CharField(help_text="Price information")
    
    class Meta:
        model = Activity
        fields = '__all__'
    
    def get_comments_count(self, obj):
        return obj.comments.count()