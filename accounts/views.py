from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .serializers import RegisterSerializer


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "User created successfully"}, status=201)
        return Response(serializer.errors, status=400)

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import UserSerializer

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = UserSerializer(user, context={'request': request})

        followers_count = user.followers.count()
        following_count = user.following.count()

        return Response({
            **serializer.data,
            "followers_count": followers_count,
            "following_count": following_count,
        })

# accounts/views.py
# accounts/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .serializers import UserSerializer
from blog.models import BlogPost

class AuthorProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # Profile info
        profile_data = UserSerializer(user, context={'request': request}).data

        # Blog stats
        blogs = BlogPost.objects.filter(author=user)
        approved_blogs = blogs.filter(is_approved=True)
        total_likes = sum(blog.likes.count() for blog in blogs)

        profile_data.update({
            "total_blogs": blogs.count(),
            "approved_blogs": approved_blogs.count(),
            "total_likes_received": total_likes,
            "blogs": [
                {
                    "title": blog.title,
                    "slug": blog.slug,
                    "is_approved": blog.is_approved,
                }
                for blog in blogs
            ]
        })

        return Response(profile_data)
    
from rest_framework.parsers import MultiPartParser, FormParser

class AuthorProfileUpdateView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]  # ✅ Allow file uploads


    def patch(self, request):
        user = request.user
        data = request.data

        user.username = data.get('username', user.username)
        user.bio = data.get('bio', user.bio)
        # ✅ Handle profile image upload
        if 'profile_image' in request.FILES:
            user.profile_image = request.FILES['profile_image']
        
        user.save()
        

        return Response({
            "message": "Profile updated successfully ✅",
            "username": user.username,
            "bio": user.bio,
            "profile_image": request.build_absolute_uri(user.profile_image.url) if user.profile_image else None,

        }, status=200)


from rest_framework import status
from .models import CustomUser

class FollowToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        try:
            target_user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

        if target_user == request.user:
            return Response({"error": "You cannot follow yourself"}, status=400)

        if target_user in request.user.following.all():
            request.user.following.remove(target_user)
            return Response({"message": "Unfollowed"})
        else:
            request.user.following.add(target_user)
            return Response({"message": "Followed"})

from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, filters
from .serializers import UserSerializer  # create this if not already
from django_filters.rest_framework import DjangoFilterBackend

User = get_user_model()

class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]  # Optional: only superusers
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['username', 'email']

# accounts/views.py
class PublicAuthorProfileView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, id):
        try:
            user = CustomUser.objects.get(pk=id)
        except CustomUser.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

        profile_data = UserSerializer(user, context={'request': request}).data

        blogs = BlogPost.objects.filter(author=user)
        approved_blogs = blogs.filter(is_approved=True)
        total_likes = sum(blog.likes.count() for blog in blogs)

        profile_data.update({
            "total_blogs": approved_blogs.count(),
            "total_likes_received": total_likes,
            "blogs": [
                {
                    "title": blog.title,
                    "slug": blog.slug,
                    "is_approved": blog.is_approved,
                    "cover_image": request.build_absolute_uri(blog.cover_image.url) if blog.cover_image else None,
                }
                for blog in approved_blogs
            ]
        })

        return Response(profile_data)

from rest_framework.generics import ListAPIView
from .models import CustomUser
from .serializers import FollowInfoSerializer
from rest_framework.permissions import AllowAny

class FollowerListView(ListAPIView):
    serializer_class = FollowInfoSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        user_id = self.kwargs['user_id']
        return CustomUser.objects.get(id=user_id).followers.all()


class FollowingListView(ListAPIView):
    serializer_class = FollowInfoSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        user_id = self.kwargs['user_id']
        return CustomUser.objects.get(id=user_id).following.all()

from blog.serializers import BlogPostSerializer
from blog.models import BlogPost

class MyBookmarksView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        blogs = user.bookmarked_blogs.all()
        serializer = BlogPostSerializer(blogs, many=True, context={'request': request})
        return Response(serializer.data)
    
# accounts/views.py
from rest_framework.generics import ListAPIView
from .models import Notification
from .serializers import NotificationSerializer
from rest_framework.permissions import IsAuthenticated

class NotificationListView(ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).order_by('-created_at')

from .models import Notification  # ✅ Add this import

class FollowToggleView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        try:
            target_user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            return Response({"error": "User not found"}, status=404)

        if target_user == request.user:
            return Response({"error": "You cannot follow yourself"}, status=400)

        if target_user in request.user.following.all():
            request.user.following.remove(target_user)
            return Response({"message": "Unfollowed"})
        else:
            request.user.following.add(target_user)

            # ✅ Create follow notification
            Notification.objects.create(
                user=target_user,
                type='follow',
                message=f"{request.user.username} started following you."
            )

            return Response({"message": "Followed"})
        
from accounts.models import Notification  # ✅ Add this import

def perform_create(self, serializer):
    blog_id = self.kwargs['blog_id']
    blog = BlogPost.objects.get(id=blog_id)

    # Save comment
    serializer.save(author=self.request.user, blog=blog)

    # ✅ Create comment notification
    if blog.author != self.request.user:
        Notification.objects.create(
            user=blog.author,
            type='comment',
            message=f"{self.request.user.username} commented on your blog '{blog.title}'."
        )
from rest_framework.generics import DestroyAPIView
from .models import Notification
from .serializers import NotificationSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

class NotificationDeleteView(DestroyAPIView):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def delete(self, request, *args, **kwargs):
        try:
            notification = Notification.objects.get(id=kwargs['pk'], user=request.user)
        except Notification.DoesNotExist:
            return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)

        notification.delete()
        return Response({'message': 'Notification deleted successfully'}, status=status.HTTP_204_NO_CONTENT)

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Notification

class DeleteAllNotificationsView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request):
        deleted_count, _ = Notification.objects.filter(user=request.user).delete()
        return Response(
            {"message": f"Deleted {deleted_count} notification(s) successfully"},
            status=status.HTTP_204_NO_CONTENT
        )
