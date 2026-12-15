from django.urls import path
from .views import add_transaction, edit_transaction, delete_transaction

urlpatterns = [
    path('add/', add_transaction, name='add_transaction'),
    path('edit/<int:id>/', edit_transaction, name='edit_transaction'),
    path('delete/<int:id>/', delete_transaction, name='delete_transaction'),
]
