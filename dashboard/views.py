
from django.shortcuts import render
from transactions.models import Transaction
from categories.models import Category
from datetime import date
from django.db.models import Q


def dashboard_view(request):

    all_transactions = Transaction.objects.all().order_by('-date')

    # Overall totals
    income = sum(
        t.amount for t in all_transactions if t.type == 'income'
    )

    expense = sum(
        t.amount for t in all_transactions if t.type == 'expense'
    )

    balance = income - expense

    # Monthly summary
    today = date.today()

    monthly_transactions = all_transactions.filter(
        date__year=today.year,
        date__month=today.month
    )

    monthly_income = sum(
        t.amount for t in monthly_transactions if t.type == 'income'
    )

    monthly_expense = sum(
        t.amount for t in monthly_transactions if t.type == 'expense'
    )

    monthly_balance = monthly_income - monthly_expense

    # Expense analysis
    total_transactions = all_transactions.count()

    expense_transactions = all_transactions.filter(type='expense')

    total_expense_transactions = expense_transactions.count()

    average_expense = (
        expense / total_expense_transactions
        if total_expense_transactions > 0 else 0
    )

    # Category-wise expenses
    category_expenses = {}

    for t in expense_transactions:
        category_name = (
            t.category.name if t.category else 'Uncategorized'
        )

        category_expenses[category_name] = (
            category_expenses.get(category_name, 0) + t.amount
        )

    if category_expenses:
        highest_category = max(
            category_expenses,
            key=category_expenses.get
        )
        highest_category_amount = category_expenses[highest_category]
    else:
        highest_category = 'No expenses'
        highest_category_amount = 0

    # Search and filters
    search = request.GET.get('search', '')
    selected_type = request.GET.get('type', '')
    selected_category = request.GET.get('category', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    transactions = all_transactions

    if search:
        transactions = transactions.filter(
            Q(category__name__icontains=search) |
            Q(type__icontains=search) |
            Q(description__icontains=search)
        )

    if selected_type:
        transactions = transactions.filter(type=selected_type)

    if selected_category:
        transactions = transactions.filter(
            category_id=selected_category
        )

    if start_date:
        transactions = transactions.filter(date__gte=start_date)

    if end_date:
        transactions = transactions.filter(date__lte=end_date)

    categories = Category.objects.all()

    # Prepare chart data
    category_labels = list(category_expenses.keys())
    category_amounts = list(category_expenses.values())

    return render(request, 'dashboard/home.html', {
        'transactions': transactions,
        'balance': balance,
        'income': income,
        'expense': expense,
        'monthly_income': monthly_income,
        'monthly_expense': monthly_expense,
        'monthly_balance': monthly_balance,
        'total_transactions': total_transactions,
        'average_expense': average_expense,
        'highest_category': highest_category,
        'highest_category_amount': highest_category_amount,
        'category_labels': category_labels,
        'category_amounts': category_amounts,
        'categories': categories,
        'search': search,
        'selected_type': selected_type,
        'selected_category': selected_category,
        'start_date': start_date,
        'end_date': end_date,
    })
