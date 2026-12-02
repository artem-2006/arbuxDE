from django.db import models


class Category(models.Model):
    category = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'category'

    def __str__(self):
        return self.category or ""


class Factory(models.Model):
    factory = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'factory'

    def __str__(self):
        return self.factory or ""


class Subcategory(models.Model):
    subcategory = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'subcategory'

    def __str__(self):
        return self.subcategory or ""


class Variants(models.Model):
    variant = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'variants'

    def __str__(self):
        return self.variant or ""


class Roles(models.Model):
    role = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'roles'

    def __str__(self):
        return self.role or ""


class Users(models.Model):
    last_name = models.TextField(blank=True, null=True)
    first_name = models.TextField(blank=True, null=True)
    ser_name = models.TextField(blank=True, null=True)
    login = models.TextField(blank=True, null=True)
    
    role = models.ForeignKey(Roles, models.DO_NOTHING, db_column='role_id', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'users'

    def __str__(self):
        return f"{self.last_name} {self.first_name}"


class Products(models.Model):
    article = models.TextField(blank=True, null=True)
    category = models.ForeignKey(Category, models.DO_NOTHING, db_column='category_id', blank=True, null=True)
    subcategory = models.ForeignKey(Subcategory, models.DO_NOTHING, db_column='subcategory_id', blank=True, null=True)
    image = models.TextField(blank=True, null=True)
    product_name = models.TextField(blank=True, null=True)
    factory = models.ForeignKey(Factory, models.DO_NOTHING, db_column='factory_id', blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    components = models.TextField(blank=True, null=True)
    price = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'products'

    def __str__(self):
        return self.product_name or ""

    @property
    def total_stock(self):
        total = 0
        for stock in self.stockitems_set.all():  
            if stock.available_count:
                total += stock.available_count
        return total

    @property
    def stock_status(self):
        if self.total_stock > 5:
            return "много"
        return "мало"

    @property
    def is_low_stock(self):
        return self.total_stock <= 3

    @property
    def final_price(self):
        has_orders_in_may = False
        
        for pos in self.orderposition_set.all():
            date_str = pos.order.order_date
            if date_str:
                
                if "05.2027" in date_str or "2027-05" in date_str:
                    has_orders_in_may = True
                    break
                
        if not has_orders_in_may and self.price:
            return round(self.price * 0.75, 2)
        return self.price


class StockItems(models.Model):
    product = models.ForeignKey(Products, models.DO_NOTHING, db_column='product_id', blank=True, null=True)
    variant = models.ForeignKey(Variants, models.DO_NOTHING, db_column='variant_id', blank=True, null=True)
    available_count = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'stock_items'


class Orders(models.Model):
    order_date = models.TextField(blank=True, null=True)
    user = models.ForeignKey(Users, models.DO_NOTHING, db_column='user_id', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'orders'


class OrderPosition(models.Model):
    order = models.ForeignKey(Orders, models.CASCADE, db_column='order_id', blank=True, null=True)
    product = models.ForeignKey(Products, models.DO_NOTHING, db_column='product_id', blank=True, null=True)
    variant = models.ForeignKey(Variants, models.DO_NOTHING, db_column='variant_id', blank=True, null=True)
    count = models.IntegerField(blank=True, null=True)
    price_of_one = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'order_position'