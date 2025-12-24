from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import Article
from .serializers import ArticleSerializer, UserSerializer, RegisterSerializer


# ViewSet для статей (CRUD операции)
class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all().order_by('-created_at')
    serializer_class = ArticleSerializer
    authentication_classes = [SessionAuthentication, TokenAuthentication]

    def get_permissions(self):
        """
        Разрешения в зависимости от действия:
        - list, retrieve: доступно всем
        - create, update, destroy: только аутентифицированным
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        """Автоматически устанавливаем автором текущего пользователя"""
        serializer.save(author=self.request.user)

    def get_queryset(self):
        """Фильтрация статей (например, по автору)"""
        queryset = Article.objects.all().order_by('-created_at')
        author_id = self.request.query_params.get('author_id', None)
        if author_id is not None:
            queryset = queryset.filter(author_id=author_id)
        return queryset

    @action(detail=False, methods=['get'])
    def my_articles(self, request):
        """Получить статьи текущего пользователя"""
        articles = Article.objects.filter(author=request.user)
        serializer = self.get_serializer(articles, many=True)
        return Response(serializer.data)


# API для пользователей
class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]


# API для регистрации
class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user_id': user.id,
                'username': user.username,
                'email': user.email
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# API для логина
class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)

        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user_id': user.id,
                'username': user.username,
                'email': user.email
            })
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_400_BAD_REQUEST
        )


# API для проверки токена
class CheckTokenAPIView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            'user_id': request.user.id,
            'username': request.user.username,
            'email': request.user.email
        })


# Статистика
class StatsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        total_articles = Article.objects.count()
        user_articles = Article.objects.filter(author=request.user).count()
        latest_article = Article.objects.last()

        return Response({
            'total_articles': total_articles,
            'user_articles': user_articles,
            'latest_article': {
                'id': latest_article.id if latest_article else None,
                'title': latest_article.title if latest_article else None,
                'created_at': latest_article.created_at if latest_article else None,
            }
        })