from django.urls import path
from django.conf import settings
from . import views

# URL patterns for the Invest app
urlpatterns = [
    # Authentication
    path('', views.home, name='invest-home'),
    path('join/', views.join, name='join'),
    path('login/', views.login_page, name='login_page'),
    path('reset/', views.reset_page, name='reset_page'),
    path('logout/', views.logout_user, name='logout'),
    
    # Dashboard & Profile
    path('dashboard/', views.homePage, name='dashboard'),
    path('edit/', views.edit, name='edit'),
    path('delete/', views.delete, name='delete'),
    
    # Chat & Learning
    path('chat/', views.chat, name='chat'),
    path('learn/', views.learn, name='learn'),
    
    # Success page
    path('done/', views.done, name='done'),
]

# Error handlers
if not settings.DEBUG:
    from .error_handlers import custom_404, custom_500, custom_403, custom_400
    
    handler404 = custom_404
    handler500 = custom_500
    handler403 = custom_403
    handler400 = custom_400