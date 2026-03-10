"""pp URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include

from banji.views import az
from login_zhuce import urls as login_zhuce_urls
from massage import urls as massage_urls
from banji import urls as banji_urls
urlpatterns = [
    path('admin/', admin.site.urls),
    path('login_zhuce/', include(login_zhuce_urls), name='login_zhuce'),
    path('massage/', include(massage_urls), name='massage'),
    path('class/', include(banji_urls), name='banji'),
]
