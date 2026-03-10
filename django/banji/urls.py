from django.urls import path
from .views import create_class, join_class, send_class_information, send_human_information, make_card, \
    update_new_human_massage,az,Update_announcement

app_name = 'banji'
urlpatterns = [
    path('create_class/', create_class.as_view(), name='create_class'),
    path('join_class/', join_class.as_view(), name='join_class'),
    path('send_class_information/', send_class_information.as_view(), name='send_class_information'),
    path('send_human_information/', send_human_information.as_view(), name='send_human_information'),
    path('make_card/', make_card.as_view(), name='make_card'),
    path('update_new_human_massage/', update_new_human_massage.as_view(), name='update_new_human_massage'),
    path('update_announcement/', Update_announcement.as_view(), name='update_announcement'),
]
