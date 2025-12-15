from openai import OpenAI, RateLimitError, AuthenticationError, APIError, BadRequestError, APIConnectionError
from django.conf import settings
from rest_framework.response import Response
from rest_framework import generics, status
from .serializers import ChatThreadSerializers, MessageSerializers
from .models import Message, ChatThread
import os

client = OpenAI(api_key=os.getenv("OPEN_API_KEY"))

# Create your views here.

class ThreadListCreateView(generics.ListCreateAPIView):
    queryset = ChatThread.objects.all()
    serializer_class = ChatThreadSerializers

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        thread = serializer.save()
        return Response(self.get_serializer(thread).data,status=status.HTTP_201_CREATED)
    
class MessageCreateView(generics.CreateAPIView):
    queryset = Message.objects.all()
    serializer_class = MessageSerializers

    def create(self, request, *args, **kwargs):
        thread_id = request.data.get('thread_id')
        user_message = request.data.get('prompt')
        if not user_message:
            return Response({'error': 'prompt is required'}, status=status.HTTP_400_BAD_REQUEST)

        thread = ChatThread.objects.filter(id=thread_id).first() if thread_id else ChatThread.objects.create(title=request.data.get('title') or 'Untitled')

        user_message_object = Message.objects.create(
            chat_thread = thread,
            prompt = user_message
        )

        print (user_message_object)

        try:
            response = client.chat.completions.create(
                model = "gpt-3.5-turbo-1106",
                messages = [{"role": "user", "content": user_message}],
                temperature = 0.5
            )

            assistant_response_text = response.choices[0].message.content
            assistant_message_obj = Message.objects.create(
                chat_thread = thread,
                prompt=user_message,
                response = assistant_response_text
            )

            serializer = MessageSerializers(instance = assistant_message_obj)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        except RateLimitError as e:
            return Response({"error": "rate_limit", "detail": str(e)}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except AuthenticationError as e:
            return Response({"error": "auth_error", "detail": str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        except BadRequestError as e:
            return Response({"error": "bad_request", "detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except APIConnectionError as e:
            return Response({"error": "api_connection_error", "detail": str(e)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except APIError as e:
            return Response({"error": "api_error", "detail": str(e)}, status=status.HTTP_502_BAD_GATEWAY)
        except Exception as e:
            return Response({"error": "unknown_error", "detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)