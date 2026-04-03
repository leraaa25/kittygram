from rest_framework import serializers

from cats.models import Cat
from .models import Like


class LikeSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()
    cat_name = serializers.CharField(source='cat.name', read_only=True)

    class Meta:
        model = Like
        fields = ('id', 'user', 'cat', 'cat_name', 'created_at')


class LikeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = ('cat',)

    def validate_cat(self, value):
        user = self.context['request'].user
        if Like.objects.filter(cat=value, user=user).exists():
            raise serializers.ValidationError(
                'Вы уже лайкнули этого кота.')
        return value


class TopCatSerializer(serializers.ModelSerializer):
    likes_count = serializers.IntegerField(read_only=True)
    owner = serializers.StringRelatedField()

    class Meta:
        model = Cat
        fields = ('id', 'name', 'color', 'owner', 'likes_count')


class CatLikeCheckSerializer(serializers.Serializer):
    is_liked = serializers.BooleanField()
    likes_count = serializers.IntegerField()
