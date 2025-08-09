from django.http import JsonResponse
from rest_framework import generics, permissions, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from django_filters.rest_framework import DjangoFilterBackend

from .models import BlogPost
from .serializers import BlogPostSerializer

from rest_framework.parsers import MultiPartParser, FormParser
from django.core.files.storage import default_storage
from django.conf import settings
import os

# Root view
def home(request):
    return JsonResponse({"message": "Welcome to the blog API!"})


# Create blog (authenticated users only)
class BlogCreateView(generics.CreateAPIView):
    queryset = BlogPost.objects.all()
    serializer_class = BlogPostSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


# Detail view for public (only approved blogs)
class BlogDetailView(generics.RetrieveAPIView):
    queryset = BlogPost.objects.filter(is_approved=True)
    serializer_class = BlogPostSerializer
    lookup_field = 'slug'
    permission_classes = [AllowAny]


# Reader-facing blog list (only approved blogs)
from django.db.models import Count
from .filters import BlogPostFilter

class PublicBlogListView(generics.ListAPIView):
    serializer_class = BlogPostSerializer
    permission_classes = [AllowAny]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = ['title', 'body', 'author__username']
    filterset_fields = ['is_approved', 'author']
    ordering_fields = ['created_at', 'updated_at', 'likes_count']

    def get_queryset(self):
        queryset = BlogPost.objects.filter(is_approved=True).annotate(
            likes_count=Count('likes')
            ).order_by('-created_at')

        author_name = self.request.query_params.get('author_name')
        if author_name:
            queryset = queryset.filter(author__username__icontains=author_name)

        return queryset



# Admin: View all blogs (approved + unapproved)
class AllBlogsView(generics.ListAPIView):
    queryset = BlogPost.objects.all()
    serializer_class = BlogPostSerializer
    permission_classes = [IsAdminUser]


# Admin: View only unapproved blogs
class UnapprovedBlogListView(generics.ListAPIView):
    serializer_class = BlogPostSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return BlogPost.objects.filter(is_approved=False)


# Admin: Approve a blog
class ApproveBlogView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        try:
            blog = BlogPost.objects.get(pk=pk)
        except BlogPost.DoesNotExist:
            return Response({"error": "Blog not found"}, status=404)

        blog.is_approved = True
        blog.save()
        return Response({"message": "Blog approved ✅"}, status=200)

# Author: View all their own blogs
class MyBlogsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        blogs = BlogPost.objects.filter(author=request.user)
        serializer = BlogPostSerializer(blogs, many=True, context={'request': request})
        return Response(serializer.data)


# Author: View only their approved blogs
class MyApprovedBlogsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        blogs = BlogPost.objects.filter(author=request.user, is_approved=True)
        serializer = BlogPostSerializer(blogs, many=True, context={'request': request})
        return Response(serializer.data)



# Author: View only their unapproved blogs
class MyUnapprovedBlogsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        blogs = BlogPost.objects.filter(author=request.user, is_approved=False)
        serializer = BlogPostSerializer(blogs, many=True, context={'request': request})
        return Response(serializer.data)


# Author: Update or Delete own blog
class BlogUpdateDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return BlogPost.objects.get(pk=pk, author=user)
        except BlogPost.DoesNotExist:
            return None

    def patch(self, request, pk):
        blog = self.get_object(pk, request.user)
        if not blog:
            return Response({'error': 'Blog not found or permission denied'}, status=404)

        serializer = BlogPostSerializer(blog, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        blog = self.get_object(pk, request.user)
        if not blog:
            return Response({'error': 'Blog not found or permission denied'}, status=404)
        blog.delete()
        return Response({'message': 'Blog deleted successfully'}, status=204)

# Comment:view part
from rest_framework import generics, permissions
from .models import Comment
from .serializers import CommentSerializer

# views.py
# blog/views.py

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import BlogPost, Comment
from .serializers import BlogPostSerializer, CommentSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticatedOrReadOnly

# ✅ GET & POST comments for a specific blog
class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        blog_id = self.kwargs['blog_id']
        return Comment.objects.filter(blog__id=blog_id)

    def perform_create(self, serializer):
        blog_id = self.kwargs['blog_id']
        serializer.save(author=self.request.user, blog_id=blog_id)


# ✅ DELETE comment (author or admin only)
class CommentDeleteView(generics.DestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Comment.objects.all()
        return Comment.objects.filter(user=user)

# blog/views.py


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status

class ImageUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        image = request.FILES.get('image')
        if not image:
            return Response({'error': 'No image provided'}, status=status.HTTP_400_BAD_REQUEST)

        # Save to media/blog_inline_images/
        from django.core.files.storage import default_storage
        from django.core.files.base import ContentFile

        path = default_storage.save(f'blog_inline_images/{image.name}', ContentFile(image.read()))
        image_url = request.build_absolute_uri('/media/' + path)

        return Response({'image_url': image_url}, status=status.HTTP_201_CREATED)

# blog/views.py

#likes counter

# blog/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import BlogPost

class LikeToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            blog = BlogPost.objects.get(pk=pk)
        except BlogPost.DoesNotExist:
            return Response({"error": "Blog not found"}, status=404)

        user = request.user
        if blog.likes.filter(id=user.id).exists():
            blog.likes.remove(user)
            return Response({"message": "Unliked"}, status=200)
        else:
            blog.likes.add(user)
            return Response({"message": "Liked"}, status=200)


# blog/views.py

class BookmarkedBlogsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        blogs = user.bookmarked_blogs.all()
        serializer = BlogPostSerializer(blogs, many=True, context={'request': request})
        return Response(serializer.data)
# blog/views.py
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from blog.models import BlogPost

class BookmarkToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        user = request.user
        try:
            blog = BlogPost.objects.get(pk=pk)
        except BlogPost.DoesNotExist:
            return Response({'error': 'Blog not found'}, status=404)

        if blog in user.bookmarked_blogs.all():
            user.bookmarked_blogs.remove(blog)
            return Response({'message': 'Bookmark removed'})
        else:
            user.bookmarked_blogs.add(blog)
            return Response({'message': 'Bookmarked successfully'})

from accounts.models import Notification  # ✅ Add this import at the top

class ApproveBlogView(APIView):
    permission_classes = [IsAdminUser]

    def patch(self, request, pk):
        try:
            blog = BlogPost.objects.get(pk=pk)
        except BlogPost.DoesNotExist:
            return Response({"error": "Blog not found"}, status=404)

        blog.is_approved = True
        blog.save()

        # ✅ Create approval notification
        Notification.objects.create(
            user=blog.author,
            type='approval',
            message=f"Your blog '{blog.title}' has been approved!"
        )

        return Response({"message": "Blog approved ✅"}, status=200)

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import BlogPost
from .serializers import BlogPostSerializer

class FollowedAuthorsBlogsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        followed_users = user.following.all()
        blogs = BlogPost.objects.filter(author__in=followed_users, is_approved=True).order_by('-created_at')
        serializer = BlogPostSerializer(blogs, many=True, context={'request': request})
        return Response(serializer.data)
