from django.urls import path
from auth_app import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('users/', views.UserListView.as_view(), name='users-list'),
    path('access-rules/', views.AccessRulesView.as_view(), name='access-rules'),
    path('access-rules/<int:rule_id>/', views.AccessRulesView.as_view(), name='access-rule-detail'),
]
