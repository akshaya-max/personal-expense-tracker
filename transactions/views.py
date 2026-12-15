
from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect, get_object_or_404
from .models import Transaction
from categories.models import Category


# Validate transaction details
def validate_transaction(request):
    amount_text = request.POST.get('amount', '').strip()
    transaction_type = request.POST.get('type', '').strip()
    description = request.POST.get('description', '').strip()
    category_id = request.POST.get('category', '').strip()

    # Validate amount
    try:
        amount = Decimal(amount_text)

        if not amount.is_finite() or amount <= 0:
            return None, "Amount must be greater than zero."

    except (InvalidOperation, ValueError):
        return None, "Please enter a valid amount."

    # Validate transaction type
    if transaction_type not in ['income', 'expense']:
        return None, "Please select a valid transaction type."

    # Validate category
    category = Category.objects.filter(id=category_id).first()

    if category is None:
        return None, "Please select a valid category."

    return {
        'amount': amount,
        'type': transaction_type,
        'description': description,
        'category': category
    }, None


# Add Transaction
def add_transaction(request):
    categories = Category.objects.all()
    error = None

    if request.method == "POST":
        data, error = validate_transaction(request)

        if data:
            Transaction.objects.create(**data)
            return redirect('dashboard')

    return render(request, 'transactions/add.html', {
        'categories': categories,
        'error': error
    })


# Delete Transaction
def delete_transaction(request, id):
    transaction = get_object_or_404(Transaction, id=id)

    if request.method == "POST":
        transaction.delete()

    return redirect('dashboard')


# Edit Transaction
def edit_transaction(request, id):
    transaction = get_object_or_404(Transaction, id=id)
    categories = Category.objects.all()
    error = None

    if request.method == "POST":
        data, error = validate_transaction(request)

        if data:
            transaction.amount = data['amount']
            transaction.type = data['type']
            transaction.description = data['description']
            transaction.category = data['category']

            transaction.save()

            return redirect('dashboard')

    return render(request, 'transactions/edit.html', {
        'transaction': transaction,
        'categories': categories,
        'error': error
    })
