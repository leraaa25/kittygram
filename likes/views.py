from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from cats.models import Cat
from .models import Like
from .permissions import IsLikeOwnerOrReadOnly
from .serializers import (
    CatLikeCheckSerializer,
    LikeCreateSerializer,
    LikeSerializer,
    TopCatSerializer,
)


class LikeViewSet(mixins.ListModelMixin,
                  mixins.RetrieveModelMixin,
                  mixins.DestroyModelMixin,
                  viewsets.GenericViewSet):
    queryset = Like.objects.select_related('cat', 'user').all()
    serializer_class = LikeSerializer
    permission_classes = (IsLikeOwnerOrReadOnly,)
    filterset_fields = ('cat', 'user')
    search_fields = ('cat__name',)
    ordering_fields = ('created_at',)

    @action(detail=False, methods=['get'],
            permission_classes=[permissions.IsAuthenticated])
    def my(self, request):
        likes = self.queryset.filter(user=request.user)
        page = self.paginate_queryset(likes)
        if page is not None:
            serializer = LikeSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = LikeSerializer(likes, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def top(self, request):
        limit = int(request.query_params.get('limit', 10))
        cats = (Cat.objects.annotate(likes_count=Count('likes'))
                .filter(likes_count__gt=0)
                .order_by('-likes_count')[:limit])
        serializer = TopCatSerializer(cats, many=True)
        return Response(serializer.data)


class CatLikeView(APIView):
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)

    def post(self, request, cat_id):
        cat = get_object_or_404(Cat, pk=cat_id)
        if Like.objects.filter(cat=cat, user=request.user).exists():
            return Response(
                {'detail': 'Вы уже лайкнули этого кота.'},
                status=status.HTTP_400_BAD_REQUEST)
        like = Like.objects.create(cat=cat, user=request.user)
        return Response(
            LikeSerializer(like).data,
            status=status.HTTP_201_CREATED)

    def delete(self, request, cat_id):
        cat = get_object_or_404(Cat, pk=cat_id)
        try:
            like = Like.objects.get(cat=cat, user=request.user)
        except Like.DoesNotExist:
            return Response(
                {'detail': 'Вы не лайкали этого кота.'},
                status=status.HTTP_404_NOT_FOUND)
        like.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    def get(self, request, cat_id):
        cat = get_object_or_404(Cat, pk=cat_id)
        is_liked = False
        if request.user.is_authenticated:
            is_liked = Like.objects.filter(
                cat=cat, user=request.user).exists()
        likes_count = cat.likes.count()
        serializer = CatLikeCheckSerializer({
            'is_liked': is_liked,
            'likes_count': likes_count,
        })
        return Response(serializer.data)
