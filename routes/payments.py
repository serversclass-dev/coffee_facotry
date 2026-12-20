from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Payment, FactoryOrder, SaleOrder
from datetime import datetime

payments_bp = Blueprint('payments', __name__)


@payments_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    ptype = request.args.get('type', '')

    query = Payment.query
    if ptype in ('to_factory', 'from_customer'):
        query = query.filter_by(payment_type=ptype)

    payments = query.order_by(Payment.date.desc()).paginate(page=page, per_page=20)

    total_to_factory = round(
        db.session.query(db.func.sum(Payment.amount))
        .filter_by(payment_type='to_factory').scalar() or 0, 2)
    total_from_customer = round(
        db.session.query(db.func.sum(Payment.amount))
        .filter_by(payment_type='from_customer').scalar() or 0, 2)

    return render_template('payments/index.html',
                           payments=payments,
                           ptype=ptype,
                           total_to_factory=total_to_factory,
                           total_from_customer=total_from_customer)


@payments_bp.route('/<int:payment_id>/delete', methods=['POST'])
def delete_payment(payment_id):
    payment = Payment.query.get_or_404(payment_id)

    # استرجاع المبلغ من الفاتورة المرتبطة
    if payment.payment_type == 'to_factory' and payment.factory_order_id:
        order = FactoryOrder.query.get(payment.factory_order_id)
        if order:
            order.amount_paid = max(0.0, round(order.amount_paid - payment.amount, 2))
    elif payment.payment_type == 'from_customer' and payment.sale_order_id:
        order = SaleOrder.query.get(payment.sale_order_id)
        if order:
            order.amount_paid = max(0.0, round(order.amount_paid - payment.amount, 2))

    db.session.delete(payment)
    db.session.commit()
    flash('تم حذف الدفعة واسترجاع المبلغ', 'success')
    return redirect(url_for('payments.index'))