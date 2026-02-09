"""
URL configuration for Transaction app

Endpoints:
- POST /transaction/          → Create single transaction (JSON) OR Upload CSV (FormData)
- GET  /transactions/<id>/    → Get all transactions for a customer
- PUT  /transaction/<id>/     → Update a specific transaction
- DELETE /transaction/<id>/   → Delete a specific transaction
"""

from django.urls import path
from .views import TransactionAPI

urlpatterns = [
    # POST: Create transaction (JSON) OR Upload CSV (multipart/form-data)
    # The same endpoint handles both based on content type
    path('transaction/', TransactionAPI.as_view(), name='transaction_create'),
    
    # GET: Retrieve transactions for a specific customer
    path('transactions/<int:customer_id>/', TransactionAPI.as_view(), name='transaction_list'),
    
    # PUT: Update a specific transaction by ID
    path('transaction/<int:id>/', TransactionAPI.as_view(), name='transaction_update'),
    
    # DELETE: Delete a specific transaction by ID  
    path('transaction/<int:id>/', TransactionAPI.as_view(), name='transaction_delete'),
]