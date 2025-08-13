# contacts/urls.py
from django.urls import path
from . import views

app_name = 'contacts'

urlpatterns = [
    path('', views.ContactListView.as_view(), name='contact_list'),
    path('add/', views.ContactCreateView.as_view(), name='contact_add'),
    path('<int:pk>/', views.ContactDetailView.as_view(), name='contact_detail'),
    path('feedback/', views.feedback_view, name='feedback'),
    path('api/contacts/', views.contacts_json, name='contacts_json'),
]
