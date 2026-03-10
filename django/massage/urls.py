from django.urls import path
from . import views
app_name = 'massage'
urlpatterns = [
    path('get_touxiang/', views.get_touxiang.as_view(), name='get_touxiang'),
    path('update_basic_information/', views.update_basic_information.as_view(), name='index'),
    path('get_basic_information/', views.get_basic_information.as_view(), name='get_basic_information'),
    path('update_add_information/', views.update_add_information.as_view(), name='update_add_information'),
    path('get_add_information/', views.get_add_information.as_view(), name='get_add_information'),
    path('update_password/', views.update_password.as_view(), name='update_password'),
]
