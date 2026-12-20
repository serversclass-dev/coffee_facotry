from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Customer, SaleOrder, Payment
from datetime import datetime

customers_bp = Blueprint('customers', __name__)


@customers_bp.route('/')
def index():
    customers = Customer.query.order_by(Customer.created_at.desc()).all()
    return render_template('customers/list.html', customers=customers)


@customers_bp.route('/new', methods=['GET', 'POST'])
def new_customer():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form.get('phone', '')
        address = request.form.get('address', '')
        customer = Customer(name=name, phone=phone, address=address)
        db.session.add(customer)
        db.session.commit()
        flash('تم إضافة الزبون بنجاح', 'success')
        return redirect(url_for('customers.index'))
    return render_template('customers/form.html', customer=None)


@customers_bp.route('/<int:customer_id>')
def detail(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    orders = SaleOrder.query.filter_by(customer_id=customer_id)\
                            .order_by(SaleOrder.date.desc()).all()
    return render_template('customers/detail.html', customer=customer, orders=orders)


@customers_bp.route('/<int:customer_id>/edit', methods=['GET', 'POST'])
def edit_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    if request.method == 'POST':
        customer.name = request.form['name']
        customer.phone = request.form.get('phone', '')
        customer.address = request.form.get('address', '')
        db.session.commit()
        flash('تم تحديث بيانات الزبون', 'success')
        return redirect(url_for('customers.detail', customer_id=customer_id))
    return render_template('customers/form.html', customer=customer)


@customers_bp.route('/<int:customer_id>/delete', methods=['POST'])
def delete_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    flash('تم حذف الزبون', 'success')
    return redirect(url_for('customers.index'))


@customers_bp.route('/<int:customer_id>/pay', methods=['POST'])
def pay_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    amount = float(request.form['amount'])
    notes = request.form.get('notes', '')
    order_id = request.form.get('order_id')

    if amount <= 0:
        flash('المبلغ يجب أن يكون أكبر من صفر', 'error')
        return redirect(url_for('customers.detail', customer_id=customer_id))

    if order_id:
        order = SaleOrder.query.get_or_404(int(order_id))
        if amount > order.debt:
            flash('المبلغ أكبر من المتبقي على هذه الفاتورة', 'error')
            return redirect(url_for('customers.detail', customer_id=customer_id))
        order.amount_paid = round(order.amount_paid + amount, 2)
        payment = Payment(
            payment_type='from_customer',
            sale_order_id=order.id,
            amount=amount,
            notes=notes
        )
        db.session.add(payment)
    else:
        # توزيع الدفعة على الفواتير الأقدم أولاً
        remaining = amount
        unpaid_orders = SaleOrder.query.filter_by(customer_id=customer_id)\
                                       .order_by(SaleOrder.date.asc()).all()
        for order in unpaid_orders:
            if remaining <= 0:
                break
            if order.debt > 0:
                pay = min(remaining, order.debt)
                order.amount_paid = round(order.amount_paid + pay, 2)
                payment = Payment(
                    payment_type='from_customer',
                    sale_order_id=order.id,
                    amount=pay,
                    notes=notes
                )
                db.session.add(payment)
                remaining = round(remaining - pay, 2)

    db.session.commit()
    flash('تم تسجيل الدفعة بنجاح', 'success')
    return redirect(url_for('customers.detail', customer_id=customer_id))