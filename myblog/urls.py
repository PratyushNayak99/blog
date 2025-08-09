from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.http import HttpResponse
from django.conf import settings
from django.conf.urls.static import static



def home_view(request):
    return HttpResponse("🚀 Backend is running!")

urlpatterns = [
    path('', home_view),  # root view
    path('admin/', admin.site.urls),
    path('api/', include('accounts.urls')),
    path('api/blogs/', include('blog.urls')),  # ✅ this is key
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/user/', include('accounts.urls')),
    path('superpanel/', include('superpanel.urls')),


    
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

    

