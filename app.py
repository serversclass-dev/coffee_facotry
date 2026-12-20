from flask import Flask
from config import Config
from models import db
from routes.dashboard import dashboard_bp
from routes.factory import factory_bp
from routes.customers import customers_bp
from routes.sales import sales_bp
from routes.inventory import inventory_bp
from routes.reports import reports_bp
from routes.payments import payments_bp

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(dashboard_bp)
app.register_blueprint(factory_bp, url_prefix='/factory')
app.register_blueprint(customers_bp, url_prefix='/customers')
app.register_blueprint(sales_bp, url_prefix='/sales')
app.register_blueprint(inventory_bp, url_prefix='/inventory')
app.register_blueprint(reports_bp, url_prefix='/reports')
app.register_blueprint(payments_bp, url_prefix='/payments')

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)