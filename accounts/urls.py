from django.urls import path
from .views import RegisterView, MeView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import AuthorProfileView
from .views import AuthorProfileUpdateView ,FollowToggleView , UserListView
from .views import PublicAuthorProfileView
from .views import FollowerListView, FollowingListView,MyBookmarksView
from .models import Notification
from .views import NotificationListView
from .views import NotificationDeleteView
from .views import DeleteAllNotificationsView


 
urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('me/', MeView.as_view(), name='me'),
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('profile/', AuthorProfileView.as_view(), name='author-profile'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('follow/<int:user_id>/', FollowToggleView.as_view(), name='follow-user'),
    path('profile/update/', AuthorProfileUpdateView.as_view(), name='author-profile-update'),
    path('<int:id>/', PublicAuthorProfileView.as_view(), name='public-author-profile'),
    path('<int:user_id>/followers/', FollowerListView.as_view(), name='follower-list'),
    path('<int:user_id>/following/', FollowingListView.as_view(), name='following-list'),
    path('bookmarks/', MyBookmarksView.as_view(), name='my-bookmarks'),
    path('notifications/', NotificationListView.as_view(), name='notifications'),
    path('notifications/delete/all/', DeleteAllNotificationsView.as_view(), name='delete-all-notifications'),
     path('notifications/<int:pk>/delete/', NotificationDeleteView.as_view(), name='notification-delete'),
    path('all/', UserListView.as_view(), name='user-list'),
    
]
