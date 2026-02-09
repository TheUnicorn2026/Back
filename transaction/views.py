from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from customer.models import Customer
from .models import Transaction
from .serializer import TransactionSerializer

import pandas as pd
from django.utils import timezone
from decimal import Decimal


class TransactionAPI(APIView):
    """
    Unified API View for Transaction CRUD operations and CSV upload
    """
    
    def post(self, request):
        """
        Handles:
        1. CSV upload (multipart/form-data with 'file' field)
        2. Single transaction creation (JSON)
        """
        
        # ========================================
        # CSV UPLOAD HANDLER
        # ========================================
        if 'file' in request.FILES:
            csv_file = request.FILES['file']
            customer_id = request.data.get('customer_id')
            
            print(f"📁 CSV Upload Request - Customer ID: {customer_id}")
            
            # Validate file type
            if not csv_file.name.lower().endswith('.csv'):
                return Response(
                    {"error": "Only CSV files are allowed"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate customer_id
            if not customer_id:
                return Response(
                    {"error": "customer_id is required"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate customer exists
            try:
                customer = Customer.objects.get(id=customer_id)
                print(f"✅ Customer found: {customer}")
            except Customer.DoesNotExist:
                return Response(
                    {"error": f"Customer with ID {customer_id} not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Read CSV file
            try:
                df = pd.read_csv(csv_file)
                print(f"📊 CSV file read successfully - {len(df)} rows found")
            except Exception as e:
                return Response(
                    {"error": f"Invalid CSV file: {str(e)}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate required columns
            required_columns = [
                'transaction_id', 'description', 'credit_amt', 
                'debit_amt', 'deposite_type', 'expense_type', 'date'
            ]
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                return Response(
                    {"error": f"Missing required columns: {', '.join(missing_columns)}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            created_count = 0
            errors = []
            
            # Process each row
            for index, row in df.iterrows():
                try:
                    # Parse and validate date
                    if pd.notna(row['date']) and row['date']:
                        transaction_date = pd.to_datetime(row['date'])
                    else:
                        transaction_date = timezone.now()
                    
                    # Parse amounts (handle NaN, empty strings, and convert to Decimal)
                    credit_amt = Decimal(str(row['credit_amt'])) if pd.notna(row['credit_amt']) and row['credit_amt'] != '' else Decimal('0')
                    debit_amt = Decimal(str(row['debit_amt'])) if pd.notna(row['debit_amt']) and row['debit_amt'] != '' else Decimal('0')
                    
                    # Validate that at least one amount is non-zero
                    if credit_amt == 0 and debit_amt == 0:
                        errors.append({
                            "row": index + 2,  # +2 because: +1 for 0-index, +1 for header row
                            "error": "Both credit_amt and debit_amt cannot be zero"
                        })
                        continue
                    
                    # Create transaction
                    Transaction.objects.create(
                        transaction_id=str(row['transaction_id']).strip(),
                        date=transaction_date,
                        credit_amt=credit_amt,
                        debit_amt=debit_amt,
                        description=str(row['description']).strip(),
                        deposite_type=str(row['deposite_type']).strip().lower(),
                        expense_type=str(row['expense_type']).strip().lower(),
                        customer_id=customer
                    )
                    created_count += 1
                    
                except Exception as e:
                    errors.append({
                        "row": index + 2,  # +2 because: +1 for 0-index, +1 for header row
                        "error": str(e)
                    })
                    print(f"❌ Error at row {index + 2}: {str(e)}")
            
            print(f"✅ CSV Processing Complete - Created: {created_count}, Errors: {len(errors)}")
            
            return Response(
                {
                    "message": "CSV processed successfully",
                    "records_created": created_count,
                    "total_rows": len(df),
                    "errors": errors if errors else []
                },
                status=status.HTTP_201_CREATED
            )
        
        # ========================================
        # SINGLE TRANSACTION JSON HANDLER
        # ========================================
        print("📝 Single Transaction Creation Request")
        serializer = TransactionSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            print(f"✅ Transaction created: {serializer.data['transaction_id']}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        print(f"❌ Validation Error: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request, customer_id=None):
        """
        Get transactions
        - If customer_id provided: return transactions for that customer
        - Otherwise: return all transactions
        """
        if customer_id:
            try:
                # Verify customer exists
                customer = Customer.objects.get(id=customer_id)
                
                # Get all transactions for this customer
                transactions = Transaction.objects.filter(customer_id=customer_id).order_by('-date')
                serializer = TransactionSerializer(transactions, many=True)
                
                print(f"✅ Found {transactions.count()} transactions for customer {customer_id}")
                return Response(serializer.data, status=status.HTTP_200_OK)
                
            except Customer.DoesNotExist:
                return Response(
                    {'error': f"Customer {customer_id} not found"}, 
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # Return all transactions if no customer_id provided
        transactions = Transaction.objects.all().order_by('-date')
        serializer = TransactionSerializer(transactions, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request, id):
        """Update a transaction"""
        try:
            transaction = Transaction.objects.get(id=id)
        except Transaction.DoesNotExist:
            return Response(
                {'error': "Transaction not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = TransactionSerializer(transaction, data=request.data)
        if serializer.is_valid():
            serializer.save()
            print(f"✅ Transaction updated: {transaction.transaction_id}")
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, id):
        """Delete a transaction"""
        try:
            transaction = Transaction.objects.get(id=id)
        except Transaction.DoesNotExist:
            return Response(
                {'error': "Transaction not found"}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        transaction_id = transaction.transaction_id
        transaction.delete()
        print(f"🗑️ Transaction deleted: {transaction_id}")
        
        return Response(
            {"message": "Transaction deleted successfully"}, 
            status=status.HTTP_204_NO_CONTENT
        )