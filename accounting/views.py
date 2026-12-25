from django.shortcuts import render, get_object_or_404
from django.db.models import Sum
from .models import Product, Customer, Supplier, PurchaseInvoice, SalesInvoice, CashTransaction

def dashboard(request):
    products = Product.objects.all()
    customers = Customer.objects.all()
    suppliers = Supplier.objects.all()
    sales_invoices = SalesInvoice.objects.all()
    purchase_invoices = PurchaseInvoice.objects.all()
    cash_txs = CashTransaction.objects.all()

    total_sales = sum(inv.total_amount for inv in sales_invoices)
    total_purchases = sum(inv.total_amount for inv in purchase_invoices)
    total_customer_debt = sum(c.current_balance for c in customers)
    total_supplier_debt = sum(s.current_balance for s in suppliers)

    cash_in = cash_txs.aggregate(total=Sum('amount_in'))['total'] or 0
    cash_sales = sum(inv.total_amount for inv in sales_invoices.filter(payment_type='cash'))
    cash_out = cash_txs.aggregate(total=Sum('amount_out'))['total'] or 0
    cash_purchases = sum(inv.total_amount for inv in purchase_invoices.filter(payment_type='cash'))
    current_cash_balance = (cash_in + cash_sales) - (cash_out + cash_purchases)

    inventory_value = sum(p.current_stock * p.purchase_price for p in products)
    low_stock_count = sum(1 for p in products if p.is_low_stock)

    gross_profit = sum(inv.total_profit for inv in sales_invoices)
    operating_expenses = cash_txs.filter(
        transaction_type__in=['shipping', 'salaries', 'operating']
    ).aggregate(total=Sum('amount_out'))['total'] or 0
    net_profit = gross_profit - operating_expenses

    context = {
        'total_sales': total_sales,
        'total_purchases': total_purchases,
        'total_customer_debt': total_customer_debt,
        'total_supplier_debt': total_supplier_debt,
        'current_cash_balance': current_cash_balance,
        'inventory_value': inventory_value,
        'net_profit': net_profit,
        'low_stock_count': low_stock_count,
        'recent_invoices': sales_invoices.order_by('-date', '-id')[:10],
    }
    return render(request, 'accounting/dashboard.html', context)

def print_invoice(request, invoice_id):
    invoice = get_object_or_404(SalesInvoice, id=invoice_id)
    return render(request, 'accounting/invoice_print.html', {'invoice': invoice})
