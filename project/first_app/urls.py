from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .api_views import ArticleViewSet, UserViewSet, RegisterAPIView, LoginAPIView, CheckTokenAPIView, StatsAPIView


router = DefaultRouter()
router.register(r'articles', ArticleViewSet, basename='article')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('article/new/', views.article_create, name='article_create'),
    path('article/<int:pk>/', views.article_detail, name='article_detail'),
    path('article/<int:pk>/edit/', views.article_edit, name='article_edit'),
    path('article/<int:pk>/delete/', views.article_delete, name='article_delete'),

    # API URL
    path('api/', include(router.urls)),
    path('api/register/', RegisterAPIView.as_view(), name='api_register'),
    path('api/login/', LoginAPIView.as_view(), name='api_login'),
    path('api/check-token/', CheckTokenAPIView.as_view(), name='api_check_token'),
    path('api/auth/', include('rest_framework.urls', namespace='rest_framework')),
    path('api/stats/', StatsAPIView.as_view(), name='api_stats'),
]