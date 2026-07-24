from django.urls import path
from . import views

urlpatterns = [
    path('', views.ticket_list, name='ticket_list'),
    path('create/', views.create_ticket, name='create_ticket'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('<str:pk>/', views.ticket_detail, name='ticket_detail'),
]