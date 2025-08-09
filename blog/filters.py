# blog/filters.py

import django_filters
from django.db.models import Count
from .models import BlogPost

class BlogPostFilter(django_filters.FilterSet):
    author_name = django_filters.CharFilter(field_name='author__username', lookup_expr='icontains')
    likes_count__gte = django_filters.NumberFilter(method='filter_likes_count_gte')
    created_at__gte = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_at__lte = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = BlogPost
        fields = ['is_approved', 'author_name', 'created_at__gte', 'created_at__lte']

    def filter_likes_count_gte(self, queryset, name, value):
        return queryset.annotate(likes_count=Count('likes')).filter(likes_count__gte=value)
