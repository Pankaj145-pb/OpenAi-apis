from rest_framework import serializers
from .models import ChatThread, Message

class MessageSerializers(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'prompt', 'response', 'created_at']

class ChatThreadSerializers(serializers.ModelSerializer):
    class Meta:
        model = ChatThread
        fields = ['id', 'title', 'created_at']