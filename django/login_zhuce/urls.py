from django.urls import path
from . import views
app_name = 'login_zhuce'
urlpatterns = [
    path('get_yanzhengma/', views.get_yanzhengma.as_view(),name='get_yanzhengma'),
    path('zhuce/', views.Zhuce.as_view(),name='zhuce'),
    path('check_uuid/', views.check_uuid.as_view(),name='check_uuid'),
    path('login/', views.login.as_view(),name='login'),
]
