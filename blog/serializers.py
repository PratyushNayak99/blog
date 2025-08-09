from rest_framework import serializers
from .models import BlogPost

class BlogPostSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source='author.username', read_only=True)

    def get_author(self, obj):
        return obj.author.username  

    class Meta:
        model = BlogPost
        fields = ['id', 'author', 'title', 'slug', 'body', 'cover_image', 'is_approved', 'created_at']

from rest_framework import serializers
from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'blog', 'author', 'content', 'created_at']
        read_only_fields = ['id', 'blog', 'author', 'created_at']

# blog/serializers.py

class BlogPostSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField(read_only=True)
    likes_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    is_bookmarked = serializers.SerializerMethodField()


    class Meta:
        model = BlogPost
        fields = [
            'id',
            'author',
            'title',
            'slug',
            'body',
            'cover_image',
            'is_approved',
            'created_at',
            'likes_count',
            'is_liked',
            'is_bookmarked',
        ]

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_is_liked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj.likes.filter(id=user.id).exists()
        return False
    def get_is_bookmarked(self, obj):
        user = self.context.get('request').user
        if user.is_authenticated:
            return obj in user.bookmarked_blogs.all()
        return False
