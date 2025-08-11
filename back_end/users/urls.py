from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, QuestionnaireViewSet, UserProfileView, UserStatusView

router = DefaultRouter()
router.register(r'questionnaire', QuestionnaireViewSet)

urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('token/', TokenObtainPairView.as_view()),
    path('refresh/', TokenRefreshView.as_view()),
    path('profile/', UserProfileView.as_view()),
    path('status/', UserStatusView.as_view()),
    path('', include(router.urls)),
]
