from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Inventory, Product, FactoryOrder, SaleOrder
from datetime import datetime

inventory_bp = Blueprint('inventory', __name__)


@inventory_bp.route('/')
def index():
    items = db.session.query(Inventory, Product)\
                      .join(Product, Inventory.product_id == Product.id)\
                      .all()

    # حركة المخزون: كل الواردات والصادرات
    factory_orders = FactoryOrder.query.order_by(FactoryOrder.date.desc()).limit(20).all()
    sale_orders = SaleOrder.query.order_by(SaleOrder.date.desc()).limit(20).all()

    movements = []
    for o in factory_orders:
        movements.append({
            'date': o.date,
            'type': 'in',
            'product': o.product.name,
            'quantity': o.quantity,
            'unit_type': o.unit_type,
            'ref': f'شراء #{o.id}'
        })
    for o in sale_orders:
        movements.append({
            'date': o.date,
            'type': 'out',
            'product': o.product.name,
            'quantity': o.quantity,
            'unit_type': o.unit_type,
            'ref': f'بيع #{o.id} — {o.customer.name}'
        })

    movements.sort(key=lambda x: x['date'], reverse=True)
    movements = movements[:30]

    return render_template('inventory/index.html', items=items, movements=movements)


@inventory_bp.route('/adjust', methods=['POST'])
def adjust():
    product_id = int(request.form['product_id'])
    unit_type = request.form['unit_type']
    quantity = float(request.form['quantity'])
    operation = request.form['operation']  # 'add' or 'subtract'

    inv = Inventory.query.filter_by(product_id=product_id).first()
    if not inv:
        inv = Inventory(product_id=product_id, quantity_kg=0.0, quantity_pack=0.0)
        db.session.add(inv)

    if unit_type == 'kg':
        if operation == 'add':
            inv.quantity_kg = round(inv.quantity_kg + quantity, 2)
        else:
            inv.quantity_kg = max(0.0, round(inv.quantity_kg - quantity, 2))
    else:
        if operation == 'add':
            inv.quantity_pack = round(inv.quantity_pack + quantity, 2)
        else:
            inv.quantity_pack = max(0.0, round(inv.quantity_pack - quantity, 2))

    inv.last_updated = datetime.utcnow()
    db.session.commit()
    flash('تم تعديل المخزون بنجاح', 'success')
    return redirect(url_for('inventory.index'))