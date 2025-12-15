from django.contrib import admin
from django.urls import path, include
from .views import MessageCreateView, ThreadListCreateView

urlpatterns = [
    path('createthread/', ThreadListCreateView.as_view(), name="thread" ),
    path('createmessage/', MessageCreateView.as_view(), name="message" )
]
