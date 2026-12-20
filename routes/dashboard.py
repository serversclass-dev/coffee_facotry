from flask import Blueprint, render_template
from models import db, FactoryOrder, SaleOrder, Customer, Inventory, Product
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
def index():
    # ما على الموزع للمصنع
    factory_total = db.session.query(func.sum(FactoryOrder.total_amount)).scalar() or 0
    factory_paid = db.session.query(func.sum(FactoryOrder.amount_paid)).scalar() or 0
    factory_debt = round(factory_total - factory_paid, 2)

    # ما على الزبائن للموزع
    sales_total = db.session.query(func.sum(SaleOrder.total_amount)).scalar() or 0
    sales_paid = db.session.query(func.sum(SaleOrder.amount_paid)).scalar() or 0
    customers_debt = round(sales_total - sales_paid, 2)

    # عدد الزبائن
    customers_count = Customer.query.count()

    # المخزون
    inventory = Inventory.query.all()
    total_kg = round(sum(i.quantity_kg for i in inventory), 2)
    total_pack = round(sum(i.quantity_pack for i in inventory), 2)

    # آخر 5 عمليات شراء من المصنع
    recent_factory = FactoryOrder.query.order_by(FactoryOrder.date.desc()).limit(5).all()

    # آخر 5 مبيعات
    recent_sales = SaleOrder.query.order_by(SaleOrder.date.desc()).limit(5).all()

    # الزبائن الأكثر ديناً
    top_debtors = sorted(Customer.query.all(), key=lambda c: c.total_debt, reverse=True)[:5]

    return render_template('dashboard.html',
                           factory_debt=factory_debt,
                           customers_debt=customers_debt,
                           customers_count=customers_count,
                           total_kg=total_kg,
                           total_pack=total_pack,
                           recent_factory=recent_factory,
                           recent_sales=recent_sales,
                           top_debtors=top_debtors)