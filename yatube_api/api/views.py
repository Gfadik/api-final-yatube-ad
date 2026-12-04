from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework import filters, mixins, serializers, viewsets
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import (
    SAFE_METHODS, AllowAny, BasePermission, IsAuthenticatedOrReadOnly,
)

from posts.models import Group, Post

from .serializers import (
    CommentSerializer, FollowSerializer, GroupSerializer, PostSerializer,
)


class IsAuthorOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or obj.author_id == request.user.pk


class PostPagination(LimitOffsetPagination):
    def get_limit(self, request):
        limit = super().get_limit(request)
        if limit is None and self.offset_query_param in request.query_params:
            return 20
        return limit


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related('author').order_by('pk')
    serializer_class = PostSerializer
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)
    pagination_class = PostPagination

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)

    def get_post(self):
        return get_object_or_404(Post, pk=self.kwargs['post_id'])

    def get_queryset(self):
        return self.get_post().comments.select_related('author').order_by('pk')

    def perform_create(self, serializer):
        serializer.save(author=self.request.user, post=self.get_post())


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Group.objects.order_by('pk')
    serializer_class = GroupSerializer
    permission_classes = (AllowAny,)


class FollowViewSet(mixins.ListModelMixin, mixins.CreateModelMixin,
                    viewsets.GenericViewSet):
    serializer_class = FollowSerializer
    filter_backends = (filters.SearchFilter,)
    search_fields = ('following__username',)

    def get_queryset(self):
        return self.request.user.follows.select_related('user', 'following')

    def perform_create(self, serializer):
        user = self.request.user
        following = serializer.validated_data['following']
        try:
            with transaction.atomic():
                serializer.save(user=user)
        except IntegrityError:
            if user.follows.filter(following=following).exists():
                raise serializers.ValidationError(
                    'Вы уже подписаны на этого пользователя.'
                )
            raise
