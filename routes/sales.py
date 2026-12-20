from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, SaleOrder, Customer, Product, Payment, Inventory
from datetime import datetime

sales_bp = Blueprint('sales', __name__)


def _safe_float(val, default=0.0):
    try:
        v = str(val).strip()
        return float(v) if v else default
    except (ValueError, TypeError):
        return default


@sales_bp.route('/')
def index():
    orders = SaleOrder.query.order_by(SaleOrder.date.desc()).all()
    total_debt = round(sum(o.debt for o in orders), 2)
    return render_template('sales/list.html', orders=orders, total_debt=total_debt)


@sales_bp.route('/new', methods=['GET', 'POST'])
def new_sale():
    customers = Customer.query.order_by(Customer.name).all()
    products = Product.query.all()
    if request.method == 'POST':
        customer_id  = int(request.form['customer_id'])
        product_id   = int(request.form['product_id'])
        quantity     = _safe_float(request.form['quantity'])
        unit_type    = request.form['unit_type']
        unit_price   = _safe_float(request.form['unit_price'])
        amount_paid  = _safe_float(request.form.get('amount_paid', 0))
        notes        = request.form.get('notes', '')
        date_str     = request.form.get('date', '')
        date         = datetime.strptime(date_str, '%Y-%m-%dT%H:%M') if date_str else datetime.utcnow()

        total_amount = round(quantity * unit_price, 2)

        # التحقق من المخزون
        inv = Inventory.query.filter_by(product_id=product_id).first()
        if inv:
            if unit_type == 'kg' and inv.quantity_kg < quantity:
                flash(f'المخزون غير كافٍ — المتاح: {inv.quantity_kg} كيلو', 'error')
                return render_template('sales/form.html', customers=customers,
                                       products=products,
                                       now=datetime.now().strftime('%Y-%m-%dT%H:%M'))
            if unit_type == 'pack' and inv.quantity_pack < quantity:
                flash(f'المخزون غير كافٍ — المتاح: {inv.quantity_pack} عبوة', 'error')
                return render_template('sales/form.html', customers=customers,
                                       products=products,
                                       now=datetime.now().strftime('%Y-%m-%dT%H:%M'))

        order = SaleOrder(
            customer_id=customer_id,
            product_id=product_id,
            quantity=quantity,
            unit_type=unit_type,
            unit_price=unit_price,
            total_amount=total_amount,
            amount_paid=amount_paid,
            notes=notes,
            date=date
        )
        db.session.add(order)
        db.session.flush()

        if amount_paid > 0:
            payment = Payment(
                payment_type='from_customer',
                sale_order_id=order.id,
                amount=amount_paid,
                date=date,
                notes='دفعة عند التسليم'
            )
            db.session.add(payment)

        # خصم من المخزون
        if inv:
            if unit_type == 'kg':
                inv.quantity_kg = round(inv.quantity_kg - quantity, 2)
            else:
                inv.quantity_pack = round(inv.quantity_pack - quantity, 2)
            inv.last_updated = datetime.utcnow()

        db.session.commit()
        flash('تم إضافة فاتورة البيع بنجاح', 'success')
        return redirect(url_for('customers.detail', customer_id=customer_id))

    return render_template('sales/form.html', customers=customers,
                           products=products,
                           now=datetime.now().strftime('%Y-%m-%dT%H:%M'))


@sales_bp.route('/<int:order_id>')
def detail(order_id):
    order = SaleOrder.query.get_or_404(order_id)
    return render_template('sales/detail.html', order=order)


@sales_bp.route('/<int:order_id>/pay', methods=['POST'])
def pay_order(order_id):
    order = SaleOrder.query.get_or_404(order_id)
    amount = _safe_float(request.form.get('amount', 0))
    notes  = request.form.get('notes', '')

    if amount <= 0:
        flash('المبلغ يجب أن يكون أكبر من صفر', 'error')
        return redirect(url_for('sales.detail', order_id=order_id))

    if amount > order.debt:
        flash('المبلغ أكبر من المتبقي', 'error')
        return redirect(url_for('sales.detail', order_id=order_id))

    payment = Payment(
        payment_type='from_customer',
        sale_order_id=order_id,
        amount=amount,
        notes=notes
    )
    db.session.add(payment)
    order.amount_paid = round(order.amount_paid + amount, 2)
    db.session.commit()
    flash('تم تسجيل الدفعة بنجاح', 'success')
    return redirect(url_for('sales.detail', order_id=order_id))