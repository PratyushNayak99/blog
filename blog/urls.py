from django.urls import path
from .views import (
    home,
    BlogCreateView,
    AllBlogsView,
    ApproveBlogView,
    UnapprovedBlogListView,
    ApproveBlogView,
    BlogDetailView,
    MyBlogsView,
    MyApprovedBlogsView,
    MyUnapprovedBlogsView,
    BlogUpdateDeleteView,
    PublicBlogListView,
    CommentListCreateView,
    ImageUploadView,
    CommentListCreateView, 
    CommentDeleteView,
    LikeToggleView,
    BookmarkToggleView, 
    BookmarkedBlogsView,
    FollowedAuthorsBlogsView

)

urlpatterns = [
    path('', home, name='home'),
    path('create/', BlogCreateView.as_view(), name='create_blog'),
    path('list/', AllBlogsView.as_view(), name='list_blogs'),
    path('approved/', ApproveBlogView.as_view(), name='approved-blogs'),
    path('unapproved/', UnapprovedBlogListView.as_view(), name='unapproved-blogs'),
    path('approve/<int:pk>/', ApproveBlogView.as_view(), name='approve_blog'),
    path('myblogs/', MyBlogsView.as_view(), name='my_blogs'),
    path('myblogs/approved/', MyApprovedBlogsView.as_view(), name='my-approved-blogs'),
    path('myblogs/unapproved/', MyUnapprovedBlogsView.as_view(), name='my-unapproved-blogs'),
    path('update/<int:pk>/', BlogUpdateDeleteView.as_view(), name='update-blog'),
    path('delete/<int:pk>/', BlogUpdateDeleteView.as_view(), name='delete-blog'),
    path('upload-image/', ImageUploadView.as_view(), name='upload-blog-image'),
    path('like/<int:pk>/', LikeToggleView.as_view(), name='like-blog'),
    # ✅ Use only this for GET and POST
    path('<int:blog_id>/comments/', CommentListCreateView.as_view(), name='blog-comments'),

    # ✅ Delete specific comment by ID
    path('comments/<int:pk>/delete/', CommentDeleteView.as_view(), name='comment-delete'),
    path('<int:pk>/like/', LikeToggleView.as_view(), name='blog-like'),
    path('bookmark/<int:pk>/', BookmarkToggleView.as_view(), name='bookmark-blog'),
    path('bookmarks/', BookmarkedBlogsView.as_view(), name='bookmarked-blogs'),
    path('followed/blogs/', FollowedAuthorsBlogsView.as_view(), name='followed-blogs'),

    # ✅ These should be LAST
    path('all/', PublicBlogListView.as_view(), name='blog-list'),
    path('<slug:slug>/', BlogDetailView.as_view(), name='blog-detail'),
]




   
