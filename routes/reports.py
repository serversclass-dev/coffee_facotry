from flask import Blueprint, render_template, request
from models import db, FactoryOrder, SaleOrder, Customer, Payment, Product
from sqlalchemy import func
from datetime import datetime, timedelta

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/')
def index():
    date_from_str = request.args.get('date_from', '')
    date_to_str   = request.args.get('date_to', '')

    date_from = datetime.strptime(date_from_str, '%Y-%m-%d') if date_from_str else datetime.utcnow() - timedelta(days=30)
    date_to   = datetime.strptime(date_to_str,   '%Y-%m-%d') if date_to_str   else datetime.utcnow()
    date_to_end = date_to.replace(hour=23, minute=59, second=59)

    # Quick-range helpers passed to template
    now = datetime.utcnow()
    range_7  = (now - timedelta(days=7)).strftime('%Y-%m-%d')
    range_30 = (now - timedelta(days=30)).strftime('%Y-%m-%d')
    range_90 = (now - timedelta(days=90)).strftime('%Y-%m-%d')
    today_str = now.strftime('%Y-%m-%d')

    # مبيعات الفترة
    sales_in_period = SaleOrder.query.filter(
        SaleOrder.date >= date_from,
        SaleOrder.date <= date_to_end
    ).all()
    total_sales      = round(sum(o.total_amount for o in sales_in_period), 2)
    total_sales_paid = round(sum(o.amount_paid  for o in sales_in_period), 2)
    total_sales_debt = round(total_sales - total_sales_paid, 2)

    # مشتريات الفترة
    purchases_in_period = FactoryOrder.query.filter(
        FactoryOrder.date >= date_from,
        FactoryOrder.date <= date_to_end
    ).all()
    total_purchases      = round(sum(o.total_amount for o in purchases_in_period), 2)
    total_purchases_paid = round(sum(o.amount_paid  for o in purchases_in_period), 2)
    total_purchases_debt = round(total_purchases - total_purchases_paid, 2)

    # إجمالي الديون الكلية
    all_factory_debt   = round(sum(o.debt        for o in FactoryOrder.query.all()), 2)
    all_customers_debt = round(sum(c.total_debt  for c in Customer.query.all()),     2)

    # الزبائن مرتبين حسب الدين
    customers_sorted = sorted(Customer.query.all(), key=lambda c: c.total_debt, reverse=True)

    # مبيعات حسب المنتج
    product_sales = {}
    for o in sales_in_period:
        key = f"{o.product.name} ({'كيلو' if o.unit_type == 'kg' else 'عبوة'})"
        if key not in product_sales:
            product_sales[key] = {'quantity': 0, 'total': 0}
        product_sales[key]['quantity'] = round(product_sales[key]['quantity'] + o.quantity, 2)
        product_sales[key]['total']    = round(product_sales[key]['total']    + o.total_amount, 2)

    # آخر المدفوعات
    recent_payments = Payment.query.order_by(Payment.date.desc()).limit(15).all()

    return render_template('reports/index.html',
        date_from=date_from.strftime('%Y-%m-%d'),
        date_to=date_to.strftime('%Y-%m-%d'),
        today_str=today_str,
        range_7=range_7,
        range_30=range_30,
        range_90=range_90,
        total_sales=total_sales,
        total_sales_paid=total_sales_paid,
        total_sales_debt=total_sales_debt,
        total_purchases=total_purchases,
        total_purchases_paid=total_purchases_paid,
        total_purchases_debt=total_purchases_debt,
        all_factory_debt=all_factory_debt,
        all_customers_debt=all_customers_debt,
        customers_sorted=customers_sorted,
        product_sales=product_sales,
        recent_payments=recent_payments,
    )