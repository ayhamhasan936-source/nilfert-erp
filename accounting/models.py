from django.db import models
from django.db.models import Sum
from django.utils import timezone

class Product(models.Model):
    code = models.CharField(max_length=20, unique=True, verbose_name="كود الصنف")
    name = models.CharField(max_length=200, verbose_name="مواصفات البضاعة")
    unit = models.CharField(max_length=50, verbose_name="الوحدة")
    purchase_price = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="سعر الشراء")
    sale_price = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="سعر المبيع")
    opening_stock = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="رصيد أول المدة")
    min_stock_alert = models.DecimalField(max_digits=12, decimal_places=2, default=10, verbose_name="الحد الأدنى للتنبيه")

    @property
    def total_in(self):
        return self.purchaseitem_set.aggregate(total=Sum('quantity'))['total'] or 0

    @property
    def total_out(self):
        return self.salesitem_set.aggregate(total=Sum('quantity'))['total'] or 0

    @property
    def current_stock(self):
        return self.opening_stock + self.total_in - self.total_out

    @property
    def is_low_stock(self):
        return self.current_stock <= self.min_stock_alert

    def __str__(self):
        return f"{self.code} - {self.name}"

    class Meta:
        verbose_name = "صنف"
        verbose_name_plural = "1. المخزون والأصناف"

class Customer(models.Model):
    name = models.CharField(max_length=200, verbose_name="اسم العميل")
    phone_address = models.CharField(max_length=250, blank=True, verbose_name="رقم الهاتف / العنوان")
    opening_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="الرصيد الافتتاحي (لنا)")

    @property
    def current_balance(self):
        credit_sales = sum(inv.total_amount for inv in self.salesinvoice_set.filter(payment_type='credit'))
        payments = self.cashtransaction_set.filter(transaction_type='customer_payment').aggregate(total=Sum('amount_in'))['total'] or 0
        return self.opening_balance + credit_sales - payments

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "عميل"
        verbose_name_plural = "4. كشف حساب العملاء"

class Supplier(models.Model):
    name = models.CharField(max_length=200, verbose_name="اسم المورد")
    phone_address = models.CharField(max_length=250, blank=True, verbose_name="رقم الهاتف / العنوان")
    opening_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="الرصيد الافتتاحي (علينا)")

    @property
    def current_balance(self):
        credit_purchases = sum(inv.total_amount for inv in self.purchaseinvoice_set.filter(payment_type='credit'))
        payments = self.cashtransaction_set.filter(transaction_type='supplier_payment').aggregate(total=Sum('amount_out'))['total'] or 0
        return self.opening_balance + credit_purchases - payments

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "مورد"
        verbose_name_plural = "5. كشف حساب الموردين"

class PurchaseInvoice(models.Model):
    PAYMENT_CHOICES = [('cash', 'نقدي'), ('credit', 'آجل على الحساب')]
    invoice_number = models.CharField(max_length=50, unique=True, verbose_name="رقم الفاتورة")
    date = models.DateField(default=timezone.now, verbose_name="التاريخ")
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, verbose_name="اسم المورد")
    payment_type = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='credit', verbose_name="طريقة الدفع")
    notes = models.CharField(max_length=255, blank=True, verbose_name="ملاحظة")

    @property
    def total_amount(self):
        return sum(item.total_price for item in self.purchaseitem_set.all())

    def __str__(self):
        return f"فاتورة شراء #{self.invoice_number} - {self.supplier.name}"

    class Meta:
        verbose_name = "فاتورة شراء"
        verbose_name_plural = "2. الإدخالات (المشتريات)"

class PurchaseItem(models.Model):
    invoice = models.ForeignKey(PurchaseInvoice, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="مواصفات البضاعة")
    quantity = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="المقدار")
    unit_price = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="السعر")

    @property
    def total_price(self):
        return self.quantity * self.unit_price

class SalesInvoice(models.Model):
    PAYMENT_CHOICES = [('cash', 'مدفوع نقداً'), ('credit', 'آجل على الحساب')]
    invoice_number = models.CharField(max_length=50, unique=True, verbose_name="رقم الفاتورة")
    date = models.DateField(default=timezone.now, verbose_name="التاريخ")
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, verbose_name="اسم العميل")
    payment_type = models.CharField(max_length=10, choices=PAYMENT_CHOICES, default='cash', verbose_name="طريقة الدفع")
    notes = models.CharField(max_length=255, blank=True, verbose_name="ملاحظة")

    @property
    def total_amount(self):
        return sum(item.total_price for item in self.salesitem_set.all())

    @property
    def total_profit(self):
        return sum(item.profit for item in self.salesitem_set.all())

    def __str__(self):
        return f"فاتورة مبيع #{self.invoice_number} - {self.customer.name}"

    class Meta:
        verbose_name = "فاتورة مبيع"
        verbose_name_plural = "3. الإخراجات (المبيعات)"

class SalesItem(models.Model):
    invoice = models.ForeignKey(SalesInvoice, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, verbose_name="مواصفات البضاعة")
    quantity = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="المقدار")
    unit_price = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="سعر المبيع")

    @property
    def total_price(self):
        return self.quantity * self.unit_price

    @property
    def cost(self):
        return self.quantity * self.product.purchase_price

    @property
    def profit(self):
        return self.total_price - self.cost

class CashTransaction(models.Model):
    TYPE_CHOICES = [
        ('customer_payment', 'دفعة من عميل (قبض)'),
        ('supplier_payment', 'دفعة لمورد (صرف)'),
        ('shipping', 'نقل وشحن'),
        ('salaries', 'رواتب وأجور'),
        ('operating', 'مصاريف تشغيلية ونثريات'),
        ('opening', 'رصيد الصندوق الافتتاحي'),
    ]
    date = models.DateField(default=timezone.now, verbose_name="التاريخ")
    transaction_type = models.CharField(max_length=30, choices=TYPE_CHOICES, verbose_name="نوع الحركة")
    description = models.CharField(max_length=255, verbose_name="البيان / التفاصيل")
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="العميل (إن وجد)")
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="المورد (إن وجد)")
    amount_in = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="الوارد (مقبوضات +)")
    amount_out = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="الصادر (مدفوعات/مصاريف -)")
    notes = models.CharField(max_length=255, blank=True, verbose_name="ملاحظة")

    class Meta:
        verbose_name = "حركة صندوق"
        verbose_name_plural = "6. الصندوق والمصاريف"
