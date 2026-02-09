from rest_framework import serializers
from .models import Transaction
from customer.models import Customer
from deposite.models import Deposite
from expense.models import Expense

class TransactionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Transaction
        # fields = ['id', 'transaction_id', 'date', 'credit_amt', 'debit_amt', 'customer_id', 'deposit_type_id', 'expense_type_id']
        fields = '__all__'
        