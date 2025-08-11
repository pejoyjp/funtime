from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from .models import Activity, Comment
from .serializers import ActivitySerializer, CommentSerializer
from .recommendation_service import recommendation_service
from users.models import UserActivityInteraction
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for viewing activities.
    
    Provides read-only access to activities with additional actions
    for recommendations, likes, bookmarks, and comments.
    """
    queryset = Activity.objects.all()
    serializer_class = ActivitySerializer
    
    def get_permissions(self):
        """
        Allow all users to view activities, but require authentication for interactions
        """
        if self.action in ['list', 'retrieve', 'recommendations'] or (self.action == 'comments' and self.request.method == 'GET'):
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    @swagger_auto_schema(
        operation_description="Get recommendations for a specific activity based on content similarity",
        responses={200: ActivitySerializer(many=True)}
    )
    @action(detail=True, methods=['get'])
    def recommendations(self, request, pk=None):
        """Get recommendations for a specific activity"""
        activity = self.get_object()
        
        # Record view interaction if user is authenticated
        if request.user.is_authenticated:
            UserActivityInteraction.objects.get_or_create(
                user=request.user,
                activity=activity,
                interaction_type='viewed'
            )
        
        # Get recommendations
        recommended_activities = recommendation_service.get_recommendations(
            activity_id=activity.id,
            num_recommendations=6
        )
        
        serializer = self.get_serializer(recommended_activities, many=True)
        return Response(serializer.data)
    
    @swagger_auto_schema(
        operation_description="Like or unlike an activity. If already liked, it will unlike it.",
        responses={
            200: openapi.Response(
                description="Success",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'liked': openapi.Schema(type=openapi.TYPE_BOOLEAN),
                        'message': openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            )
        }
    )
    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        """Like or unlike an activity"""
        activity = self.get_object()
        user = request.user
        
        interaction, created = UserActivityInteraction.objects.get_or_create(
            user=user,
            activity=activity,
            interaction_type='liked'
        )
        
        if not created:
            # If interaction already exists, remove it (unlike)
            interaction.delete()
            return Response({'liked': False, 'message': 'Activity unliked'})
        else:
            return Response({'liked': True, 'message': 'Activity liked'})
    
    @swagger_auto_schema(
        operation_description="Bookmark or unbookmark an activity. If already bookmarked, it will unbookmark it.",
        responses={
            200: openapi.Response(
                description="Success",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'bookmarked': openapi.Schema(type=openapi.TYPE_BOOLEAN),
                        'message': openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            )
        }
    )
    @action(detail=True, methods=['post'])
    def bookmark(self, request, pk=None):
        """Bookmark or unbookmark an activity"""
        activity = self.get_object()
        user = request.user
        
        interaction, created = UserActivityInteraction.objects.get_or_create(
            user=user,
            activity=activity,
            interaction_type='bookmarked'
        )
        
        if not created:
            # If interaction already exists, remove it (unbookmark)
            interaction.delete()
            return Response({'bookmarked': False, 'message': 'Activity unbookmarked'})
        else:
            return Response({'bookmarked': True, 'message': 'Activity bookmarked'})
    
    @swagger_auto_schema(
        operation_description="Get personalized recommendations based on user preferences and past interactions",
        responses={
            200: ActivitySerializer(many=True),
            401: "Authentication required"
        }
    )
    @action(detail=False, methods=['get'])
    def personalized(self, request):
        """Get personalized recommendations based on user preferences and interactions"""
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
        
        user = request.user
        
        # Get user's liked activities to understand preferences
        liked_interactions = UserActivityInteraction.objects.filter(
            user=user,
            interaction_type='liked'
        ).select_related('activity')
        
        # Prepare keywords from questionnaire/user profile
        preferred_keywords = []
        if user.interests:
            # split and strip keywords
            preferred_keywords = [kw.strip() for kw in user.interests.split(',') if kw and kw.strip()]
        
        # If user has no likes yet, try to use questionnaire-based preferences first
        if not liked_interactions.exists():
            if preferred_keywords:
                excluded_ids = UserActivityInteraction.objects.filter(
                    user=user
                ).values_list('activity_id', flat=True)
                recommendations = recommendation_service.get_recommendations_by_preferences(
                    preferred_types=[],
                    preferred_keywords=preferred_keywords,
                    excluded_ids=list(excluded_ids),
                    num_recommendations=10
                )
                serializer = self.get_serializer(recommendations, many=True)
                return Response(serializer.data)
            
            # Fallback: If no preferences available at all, return popular activities
            popular_activities = Activity.objects.filter(rating__gte=4.0).order_by('-rating')[:10]
            serializer = self.get_serializer(popular_activities, many=True)
            return Response(serializer.data)
        
        # Extract preferred activity types from liked activities
        preferred_types = []
        for interaction in liked_interactions:
            activity_types = interaction.activity.activity_type.split('•')
            preferred_types.extend([t.strip() for t in activity_types])
        
        # Get activities user has already interacted with
        excluded_ids = UserActivityInteraction.objects.filter(
            user=user
        ).values_list('activity_id', flat=True)
        
        # Get personalized recommendations combining likes-derived types and questionnaire keywords
        recommendations = recommendation_service.get_recommendations_by_preferences(
            preferred_types=preferred_types,
            preferred_keywords=preferred_keywords,
            excluded_ids=list(excluded_ids),
            num_recommendations=10
        )
        
        serializer = self.get_serializer(recommendations, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        """Override retrieve to record view interaction"""
        instance = self.get_object()
        
        # Record view interaction if user is authenticated
        if request.user.is_authenticated:
            UserActivityInteraction.objects.get_or_create(
                user=request.user,
                activity=instance,
                interaction_type='viewed'
            )
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    @swagger_auto_schema(
        method='get',
        operation_description="Get all comments for an activity",
        responses={200: CommentSerializer(many=True)}
    )
    @swagger_auto_schema(
        method='post',
        operation_description="Create a new comment for an activity",
        request_body=CommentSerializer,
        responses={
            201: CommentSerializer(),
            401: "Authentication required",
            400: "Invalid data"
        }
    )
    @action(detail=True, methods=['get', 'post'])
    def comments(self, request, pk=None):
        """Get comments for an activity or create a new comment"""
        activity = self.get_object()
        
        if request.method == 'GET':
            # Get all comments for this activity (only parent comments)
            comments = activity.comments.filter(parent=None).order_by('-created_at')
            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)
        
        elif request.method == 'POST':
            # Create a new comment
            if not request.user.is_authenticated:
                return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)
            
            serializer = CommentSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save(user=request.user, activity=activity)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CommentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing comments.
    
    Users can only modify their own comments.
    Supports nested comments through the reply action.
    """
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def get_queryset(self):
        # Users can only modify their own comments
        return Comment.objects.filter(user=self.request.user)
    
    @swagger_auto_schema(
        operation_description="Reply to an existing comment",
        request_body=CommentSerializer,
        responses={
            201: CommentSerializer(),
            400: "Invalid data"
        }
    )
    @action(detail=True, methods=['post'])
    def reply(self, request, pk=None):
        """Reply to a comment"""
        parent_comment = self.get_object()
        
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(
                user=request.user,
                activity=parent_comment.activity,
                parent=parent_comment
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
