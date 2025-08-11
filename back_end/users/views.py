from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from .serializers import RegisterSerializer, QuestionnaireQuestionSerializer, QuestionnaireAnswerSerializer, UserProfileSerializer, UserStatusSerializer
from .models import User, QuestionnaireQuestion, QuestionnaireAnswer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


class RegisterView(APIView):
    """API endpoint for user registration"""
    
    @swagger_auto_schema(
        operation_description="Register a new user",
        request_body=RegisterSerializer,
        responses={
            201: openapi.Response(
                description="User created successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING)
                    }
                )
            ),
            400: "Invalid data"
        }
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        print(request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class QuestionnaireViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for managing questionnaire questions and answers.
    
    Provides endpoints to get questions and submit answers.
    """
    queryset = QuestionnaireQuestion.objects.all()
    serializer_class = QuestionnaireQuestionSerializer
    permission_classes = [AllowAny]
    
    @swagger_auto_schema(
        operation_description="Submit questionnaire answers for the authenticated user",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'answers': openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'question_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'answer': openapi.Schema(type=openapi.TYPE_STRING)
                        }
                    )
                )
            }
        ),
        responses={
            201: openapi.Response(
                description="Answers submitted successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'answers_saved': openapi.Schema(type=openapi.TYPE_INTEGER)
                    }
                )
            ),
            400: "No answers provided"
        }
    )
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def submit_answers(self, request):
        """Submit questionnaire answers"""
        user = request.user
        answers_data = request.data.get('answers', [])
        
        if not answers_data:
            return Response(
                {'error': 'No answers provided'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Clear existing answers for this user
        QuestionnaireAnswer.objects.filter(user=user).delete()
        
        # Process and save new answers
        created_answers = []
        all_interests = []
        activity_preferences = []
        
        for answer_data in answers_data:
            question_id = answer_data.get('question_id')
            answer_text = answer_data.get('answer')
            
            if not question_id or answer_text is None:
                continue
                
            try:
                question = QuestionnaireQuestion.objects.get(id=question_id)
                answer = QuestionnaireAnswer.objects.create(
                    user=user,
                    question=question,
                    answer=str(answer_text)
                )
                created_answers.append(answer)
                
                # Extract comprehensive preferences based on question analysis
                question_lower = question.question_text.lower()
                
                # Question 1: General activity types
                if 'what types of activities do you enjoy' in question_lower:
                    if isinstance(answer_text, list):
                        all_interests.extend(answer_text)
                    else:
                        all_interests.append(answer_text)
                
                # Question 6: Specific activity types  
                elif 'which specific activity types interest you' in question_lower:
                    if isinstance(answer_text, list):
                        activity_preferences.extend(answer_text)
                    else:
                        activity_preferences.append(answer_text)
                
                # Question 10: Free text interests
                elif 'interests or hobbies' in question_lower and answer_text.strip():
                    # Split by common delimiters and add to interests
                    import re
                    hobby_interests = re.split(r'[,;]+', str(answer_text))
                    all_interests.extend([h.strip() for h in hobby_interests if h.strip()])
                
                # Question 8: Important factors (can be treated as interests)
                elif 'factors are most important' in question_lower:
                    if isinstance(answer_text, list):
                        all_interests.extend(answer_text)
                    else:
                        all_interests.append(answer_text)
                        
            except QuestionnaireQuestion.DoesNotExist:
                continue
        
        # Combine all interests and preferences
        combined_interests = all_interests + activity_preferences
        
        # Create mapping from questionnaire options to database activity types
        activity_type_mapping = {
            # General categories to specific types mapping
            'Outdoor Adventures': ['farm parks', 'outdoor', 'climbing', 'adventure'],
            'Sports & Fitness': ['sports', 'climbing', 'trampoline', 'go-kart', 'paintball', 'bowling'],
            'Entertainment & Games': ['escape', 'game', 'entertainment', 'bowling', 'minigolf'],
            'Arts & Culture': ['museum', 'art', 'culture', 'craft'],
            'Food & Dining': ['dining', 'restaurant', 'food'],
            'Learning & Education': ['museum', 'education', 'learning'],
            'Social Activities': ['entertainment', 'game', 'bowling'],
            'Relaxation & Wellness': ['spa', 'wellness', 'relaxation'],
            
            # Specific activity types
            'Escape Games': ['escape'],
            'Sports Complexes': ['sports'],
            'Game & Entertainment Centers': ['game', 'entertainment'],
            'Movie Theaters': ['cinema', 'movie', 'theater'],
            'Miniature Golf': ['minigolf', 'golf'],
            'Climbing & Bouldering': ['climbing', 'boulder'],
            'Trampolines & Jumping': ['trampoline', 'jump'],
            'Go-Karting': ['go-kart', 'karting'],
            'Paintball & Laser Tag': ['paintball', 'laser'],
            'Arts & Crafts': ['art', 'craft'],
            'Farm Parks & Outdoor': ['farm', 'park', 'outdoor'],
            'Bowling': ['bowling'],
            'Museums & Cultural Sites': ['museum', 'cultural']
        }
        
        # Convert questionnaire preferences to activity type keywords
        expanded_interests = []
        for interest in combined_interests:
            expanded_interests.append(interest)
            # Add mapped keywords if available
            if interest in activity_type_mapping:
                expanded_interests.extend(activity_type_mapping[interest])
        
        # Update user profile with extracted preferences
        if expanded_interests:
            # Remove duplicates while preserving order
            unique_interests = []
            seen = set()
            for item in expanded_interests:
                if item.lower() not in seen:
                    unique_interests.append(item)
                    seen.add(item.lower())
            
            user.interests = ', '.join(unique_interests)
        
        user.completed_questionnaire = True
        user.save()
        
        return Response({
            'message': 'Questionnaire completed successfully',
            'answers_saved': len(created_answers),
            'interests_extracted': len(expanded_interests) if expanded_interests else 0
        }, status=status.HTTP_201_CREATED)
    
    @swagger_auto_schema(
        operation_description="Get the authenticated user's questionnaire answers",
        responses={
            200: openapi.Response(
                description="User's answers",
                schema=openapi.Schema(
                    type=openapi.TYPE_ARRAY,
                    items=openapi.Schema(
                        type=openapi.TYPE_OBJECT,
                        properties={
                            'question_id': openapi.Schema(type=openapi.TYPE_INTEGER),
                            'question_text': openapi.Schema(type=openapi.TYPE_STRING),
                            'answer': openapi.Schema(type=openapi.TYPE_STRING),
                            'created_at': openapi.Schema(type=openapi.TYPE_STRING, format='date-time')
                        }
                    )
                )
            )
        }
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def user_answers(self, request):
        """Get current user's questionnaire answers"""
        user = request.user
        answers = QuestionnaireAnswer.objects.filter(user=user).select_related('question')
        
        answers_data = []
        for answer in answers:
            answers_data.append({
                'question_id': answer.question.id,
                'question_text': answer.question.question_text,
                'answer': answer.answer,
                'created_at': answer.created_at
            })
        
        return Response(answers_data)


class UserProfileView(APIView):
    """
    View for managing user profile and preferences
    """
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Get the authenticated user's profile information",
        responses={200: UserProfileSerializer()}
    )
    def get(self, request):
        """Get user profile information"""
        user = request.user
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)
    
    @swagger_auto_schema(
        operation_description="Update the authenticated user's profile",
        request_body=UserProfileSerializer,
        responses={
            200: openapi.Response(
                description="Profile updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'user': openapi.Schema(type=openapi.TYPE_OBJECT)
                    }
                )
            ),
            400: "Invalid data"
        }
    )
    def patch(self, request):
        """Update user profile"""
        user = request.user
        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Profile updated successfully',
                'user': serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserStatusView(APIView):
    """
    View for managing user status
    """
    permission_classes = [IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Get the authenticated user's status",
        responses={200: UserStatusSerializer()}
    )
    def get(self, request):
        """Get user status"""
        user = request.user
        serializer = UserStatusSerializer(user)
        return Response(serializer.data)
    
    @swagger_auto_schema(
        operation_description="Update the authenticated user's status",
        request_body=UserStatusSerializer,
        responses={
            200: openapi.Response(
                description="Status updated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'status': openapi.Schema(type=openapi.TYPE_OBJECT)
                    }
                )
            ),
            400: "Invalid data"
        }
    )
    def patch(self, request):
        """Update user status"""
        user = request.user
        serializer = UserStatusSerializer(user, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Status updated successfully',
                'status': serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
