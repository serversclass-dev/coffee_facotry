from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, FactoryOrder, Product, Payment, Inventory
from datetime import datetime

factory_bp = Blueprint('factory', __name__)


def _safe_float(val, default=0.0):
    try:
        v = str(val).strip()
        return float(v) if v else default
    except (ValueError, TypeError):
        return default


@factory_bp.route('/orders')
def orders():
    orders = FactoryOrder.query.order_by(FactoryOrder.date.desc()).all()
    total_debt = round(sum(o.debt for o in orders), 2)
    return render_template('factory/orders.html', orders=orders, total_debt=total_debt)


@factory_bp.route('/orders/new', methods=['GET', 'POST'])
def new_order():
    products = Product.query.all()
    if request.method == 'POST':
        product_id  = int(request.form['product_id'])
        quantity    = _safe_float(request.form['quantity'])
        unit_type   = request.form['unit_type']
        unit_price  = _safe_float(request.form['unit_price'])
        amount_paid = _safe_float(request.form.get('amount_paid', 0))
        notes       = request.form.get('notes', '')
        date_str    = request.form.get('date', '')
        date        = datetime.strptime(date_str, '%Y-%m-%dT%H:%M') if date_str else datetime.utcnow()

        total_amount = round(quantity * unit_price, 2)

        order = FactoryOrder(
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
                payment_type='to_factory',
                factory_order_id=order.id,
                amount=amount_paid,
                date=date,
                notes='دفعة عند الاستلام'
            )
            db.session.add(payment)

        # تحديث المخزون
        inv = Inventory.query.filter_by(product_id=product_id).first()
        if not inv:
            inv = Inventory(product_id=product_id, quantity_kg=0.0, quantity_pack=0.0)
            db.session.add(inv)
        if unit_type == 'kg':
            inv.quantity_kg = round(inv.quantity_kg + quantity, 2)
        else:
            inv.quantity_pack = round(inv.quantity_pack + quantity, 2)
        inv.last_updated = datetime.utcnow()

        db.session.commit()
        flash('تم إضافة فاتورة الشراء بنجاح', 'success')
        return redirect(url_for('factory.orders'))

    return render_template('factory/new_order.html', products=products,
                           now=datetime.now().strftime('%Y-%m-%dT%H:%M'))


@factory_bp.route('/orders/<int:order_id>')
def order_detail(order_id):
    order = FactoryOrder.query.get_or_404(order_id)
    return render_template('factory/order_detail.html', order=order)


@factory_bp.route('/orders/<int:order_id>/pay', methods=['POST'])
def pay_order(order_id):
    order = FactoryOrder.query.get_or_404(order_id)
    amount = _safe_float(request.form.get('amount', 0))
    notes  = request.form.get('notes', '')

    if amount <= 0:
        flash('المبلغ يجب أن يكون أكبر من صفر', 'error')
        return redirect(url_for('factory.order_detail', order_id=order_id))

    if amount > order.debt:
        flash('المبلغ أكبر من المتبقي', 'error')
        return redirect(url_for('factory.order_detail', order_id=order_id))

    payment = Payment(
        payment_type='to_factory',
        factory_order_id=order_id,
        amount=amount,
        notes=notes
    )
    db.session.add(payment)
    order.amount_paid = round(order.amount_paid + amount, 2)
    db.session.commit()
    flash('تم تسجيل الدفعة بنجاح', 'success')
    return redirect(url_for('factory.order_detail', order_id=order_id))


@factory_bp.route('/debt')
def debt():
    orders = FactoryOrder.query.filter(
        FactoryOrder.amount_paid < FactoryOrder.total_amount
    ).order_by(FactoryOrder.date.desc()).all()
    total_debt = round(sum(o.debt for o in orders), 2)
    return render_template('factory/debt.html', orders=orders, total_debt=total_debt)


@factory_bp.route('/products')
def products():
    products = Product.query.all()
    return render_template('factory/products.html', products=products)


@factory_bp.route('/products/new', methods=['GET', 'POST'])
def new_product():
    if request.method == 'POST':
        name       = request.form['name']
        unit_type  = request.form['unit_type']
        unit_price = _safe_float(request.form['unit_price'])
        product = Product(name=name, unit_type=unit_type, unit_price=unit_price)
        db.session.add(product)
        db.session.commit()
        flash('تم إضافة المنتج بنجاح', 'success')
        return redirect(url_for('factory.products'))
    return render_template('factory/new_product.html')