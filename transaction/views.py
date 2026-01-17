import csv
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.exceptions import ValidationError
from io import TextIOWrapper
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Customer
from .models import Transaction
from .serializer import TransactionSerializer

import csv
from rest_framework.parsers import MultiPartParser, FormParser

import csv
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.exceptions import ValidationError
from io import TextIOWrapper

# Django REST Framework imports
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

# Models and Serializers
from .models import Customer, Transaction
from .serializer import TransactionSerializer


class TransactionAPI(APIView):
    
    def post(self, request):
        serializer = TransactionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request, customer_id=None):
        # If customer_id is provided, filter by customer
        if customer_id:
            try:
                # Verify customer exists
                customer = Customer.objects.get(id=customer_id)
                
                # Get all transactions for this customer
                transactions = Transaction.objects.filter(customer_id=customer_id)
                serializer = TransactionSerializer(transactions, many=True)
                
                print(f"Found {transactions.count()} transactions for customer {customer_id}")
                return Response(serializer.data, status=status.HTTP_200_OK)
                
            except Customer.DoesNotExist:
                return Response({'error': f"Customer {customer_id} not found"}, status=status.HTTP_404_NOT_FOUND)
        
        # If no customer_id provided, return all transactions
        transactions = Transaction.objects.all()
        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, id):
        try:
            transaction = Transaction.objects.get(id=id)
        except Transaction.DoesNotExist:
            return Response({'error': "Not Found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = TransactionSerializer(transaction, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, id):
        try:
            transaction = Transaction.objects.get(id=id)
        except Transaction.DoesNotExist:
            return Response({'error': "Not Found"}, status=status.HTTP_404_NOT_FOUND)
        
        transaction.delete()
        return Response({"message": "Transaction Deleted"}, status=status.HTTP_204_NO_CONTENT)