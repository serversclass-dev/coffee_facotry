from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    unit_type = db.Column(db.String(10), nullable=False, default='kg')  # 'kg' or 'pack'
    unit_price = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    factory_orders = db.relationship('FactoryOrder', backref='product', lazy=True)
    sale_orders = db.relationship('SaleOrder', backref='product', lazy=True)
    inventory = db.relationship('Inventory', backref='product', uselist=False, lazy=True)

    def __repr__(self):
        return f'<Product {self.name}>'


class FactoryOrder(db.Model):
    __tablename__ = 'factory_orders'
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    unit_type = db.Column(db.String(10), nullable=False, default='kg')
    unit_price = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    amount_paid = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    payments = db.relationship('Payment', backref='factory_order',
                                lazy=True, foreign_keys='Payment.factory_order_id')

    @property
    def debt(self):
        return round(self.total_amount - self.amount_paid, 2)

    @property
    def is_paid(self):
        return self.debt <= 0


class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(30), default='')
    address = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sale_orders = db.relationship('SaleOrder', backref='customer', lazy=True)

    @property
    def total_debt(self):
        return round(sum(o.debt for o in self.sale_orders), 2)

    @property
    def total_purchases(self):
        return round(sum(o.total_amount for o in self.sale_orders), 2)

    def __repr__(self):
        return f'<Customer {self.name}>'


class SaleOrder(db.Model):
    __tablename__ = 'sale_orders'
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    quantity = db.Column(db.Float, nullable=False)
    unit_type = db.Column(db.String(10), nullable=False, default='kg')
    unit_price = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    amount_paid = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    payments = db.relationship('Payment', backref='sale_order',
                                lazy=True, foreign_keys='Payment.sale_order_id')

    @property
    def debt(self):
        return round(self.total_amount - self.amount_paid, 2)

    @property
    def is_paid(self):
        return self.debt <= 0


class Payment(db.Model):
    __tablename__ = 'payments'
    id = db.Column(db.Integer, primary_key=True)
    payment_type = db.Column(db.String(20), nullable=False)  # 'to_factory' or 'from_customer'
    factory_order_id = db.Column(db.Integer, db.ForeignKey('factory_orders.id'), nullable=True)
    sale_order_id = db.Column(db.Integer, db.ForeignKey('sale_orders.id'), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Inventory(db.Model):
    __tablename__ = 'inventory'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False, unique=True)
    quantity_kg = db.Column(db.Float, default=0.0)
    quantity_pack = db.Column(db.Float, default=0.0)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)