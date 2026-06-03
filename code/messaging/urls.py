from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('new/<int:listing_pk>/', views.start_conversation, name='new'),
    path('<int:pk>/', views.conversation_detail, name='conversation'),
]
