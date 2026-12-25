from django.contrib import admin
from .models import Product, Customer, Supplier, PurchaseInvoice, PurchaseItem, SalesInvoice, SalesItem, CashTransaction

admin.site.site_header = "شركة نيلفرت للتجارة الزراعية ذ.م.م"
admin.site.site_title = "النظام المحاسبي المتكامل"

class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 1

@admin.register(PurchaseInvoice)
class PurchaseInvoiceAdmin(admin.ModelAdmin):
    inlines = [PurchaseItemInline]
    list_display = ('invoice_number', 'date', 'supplier', 'payment_type', 'total_amount')

class SalesItemInline(admin.TabularInline):
    model = SalesItem
    extra = 1

@admin.register(SalesInvoice)
class SalesInvoiceAdmin(admin.ModelAdmin):
    inlines = [SalesItemInline]
    list_display = ('invoice_number', 'date', 'customer', 'payment_type', 'total_amount', 'total_profit')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'unit', 'purchase_price', 'sale_price', 'current_stock', 'is_low_stock')

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_address', 'opening_balance', 'current_balance')

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_address', 'opening_balance', 'current_balance')

@admin.register(CashTransaction)
class CashTransactionAdmin(admin.ModelAdmin):
    list_display = ('date', 'transaction_type', 'description', 'amount_in', 'amount_out')
