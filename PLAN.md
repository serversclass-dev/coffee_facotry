# 📦 منظومة إدارة الموزع — مصنع بون قهوة اليمن
## `Distributor Management System — Yemen Coffee Factory`

---

## 🧭 نظرة عامة على المنظومة

```
[ المصنع ] ──► [ الموزع ] ──► [ الزبائن ]
   ▲                │               │
   │   (ديون)       │   (ديون)      │
   └────────────────┴───────────────┘
```

المنظومة مبنية بـ **Python + Flask** وتخدم طرفاً واحداً فقط: **الموزع**.  
هدفها أن يعرف الموزع في أي لحظة:
- كم يدين للمصنع
- كم يدين له الزبائن
- كم عنده من المخزون
- تاريخ كل عملية بالتفصيل

---

## 🗂️ هيكل البيانات (Data Model)

### 1. `Product` — المنتجات
| الحقل | النوع | الوصف |
|---|---|---|
| id | INT | معرف |
| name | VARCHAR | اسم المنتج (مثل: بون سادة، بون هيل) |
| unit_type | ENUM | `kg` كيلو / `pack` عبوة |
| unit_price | DECIMAL | السعر الافتراضي للوحدة |

---

### 2. `FactoryOrder` — مشتريات الموزع من المصنع
| الحقل | النوع | الوصف |
|---|---|---|
| id | INT | معرف |
| date | DATETIME | تاريخ ووقت الاستلام |
| product_id | FK | المنتج |
| quantity | DECIMAL | الكمية (كيلو أو عبوات) |
| unit_type | ENUM | `kg` / `pack` |
| unit_price | DECIMAL | سعر الشراء |
| total_amount | DECIMAL | المبلغ الكلي |
| amount_paid | DECIMAL | المدفوع حتى الآن |
| debt | DECIMAL | `total_amount - amount_paid` |
| notes | TEXT | ملاحظات |

---

### 3. `Customer` — الزبائن
| الحقل | النوع | الوصف |
|---|---|---|
| id | INT | معرف |
| name | VARCHAR | اسم الزبون |
| phone | VARCHAR | رقم الهاتف |
| address | TEXT | العنوان |
| total_debt | DECIMAL | إجمالي الدين الحالي |
| created_at | DATETIME | تاريخ الإضافة |

---

### 4. `SaleOrder` — مبيعات الموزع للزبائن
| الحقل | النوع | الوصف |
|---|---|---|
| id | INT | معرف |
| customer_id | FK | الزبون |
| date | DATETIME | تاريخ ووقت التسليم |
| product_id | FK | المنتج |
| quantity | DECIMAL | الكمية |
| unit_type | ENUM | `kg` / `pack` |
| unit_price | DECIMAL | سعر البيع |
| total_amount | DECIMAL | المبلغ الكلي |
| amount_paid | DECIMAL | المدفوع حتى الآن |
| debt | DECIMAL | `total_amount - amount_paid` |
| notes | TEXT | ملاحظات |

---

### 5. `Payment` — سجل المدفوعات
| الحقل | النوع | الوصف |
|---|---|---|
| id | INT | معرف |
| payment_type | ENUM | `to_factory` / `from_customer` |
| reference_id | INT | id الفاتورة المرتبطة |
| amount | DECIMAL | المبلغ المدفوع |
| date | DATETIME | التاريخ |
| notes | TEXT | ملاحظات |

---

### 6. `Inventory` — المخزون الحالي
| الحقل | النوع | الوصف |
|---|---|---|
| id | INT | معرف |
| product_id | FK | المنتج |
| quantity_kg | DECIMAL | الكمية بالكيلو |
| quantity_pack | DECIMAL | الكمية بالعبوات |
| last_updated | DATETIME | آخر تحديث |

---

## 🔄 منطق الأعمال (Business Logic)

### حسابات الديون التلقائية:
```
دين الموزع للمصنع  = Σ (FactoryOrder.total_amount) - Σ (FactoryOrder.amount_paid)
دين الزبون للموزع = Σ (SaleOrder.total_amount)     - Σ (SaleOrder.amount_paid)
```

### تحديث المخزون:
```
عند الشراء من المصنع  → inventory += quantity
عند البيع للزبون      → inventory -= quantity
```

---

## 🖥️ صفحات التطبيق (Pages / Routes)

### Dashboard `/`
```
┌─────────────────────────────────────────┐
│  💰 ما عليك للمصنع:   15,000 ريال      │
│  💵 ما لك من الزبائن: 23,500 ريال      │
│  📦 المخزون الحالي:   250 كيلو / 80 عبوة│
│  👥 عدد الزبائن:      18               │
└─────────────────────────────────────────┘
```

### `/factory/orders` — مشتريات من المصنع
- جدول بكل الفواتير
- إضافة فاتورة شراء جديدة
- تسجيل دفعة جزئية أو كاملة

### `/factory/debt` — ديون المصنع
- إجمالي المتبقي
- تفاصيل كل فاتورة وما سدد منها

### `/customers` — الزبائن
- قائمة الزبائن
- إضافة زبون جديد
- صفحة تفاصيل كل زبون (ديونه، مشترياته)

### `/customers/<id>/sales` — مبيعات لزبون
- جدول بكل فواتير هذا الزبون
- إضافة فاتورة بيع جديدة
- تسجيل دفعة

### `/sales/new` — فاتورة بيع جديدة
- اختيار الزبون
- اختيار المنتج
- الكمية (كيلو أو عبوة)
- السعر
- دفع فوري أو بالدين

### `/inventory` — المخزون
- الكميات الحالية لكل منتج
- سجل الحركة (وارد / صادر)

### `/reports` — التقارير
- ديون كل زبون
- إجمالي المبيعات بالتاريخ
- المدفوع والمتبقي

---

## 🏗️ هيكل المشروع

```
distributor_app/
│
├── app.py                  # نقطة البداية Flask
├── config.py               # الإعدادات (DB, SECRET_KEY)
├── models.py               # SQLAlchemy Models
│
├── routes/
│   ├── dashboard.py        # الصفحة الرئيسية
│   ├── factory.py          # المصنع والمشتريات
│   ├── customers.py        # الزبائن
│   ├── sales.py            # المبيعات
│   ├── inventory.py        # المخزون
│   └── reports.py          # التقارير
│
├── templates/
│   ├── base.html           # القالب الأساسي
│   ├── dashboard.html
│   ├── factory/
│   │   ├── orders.html
│   │   └── debt.html
│   ├── customers/
│   │   ├── list.html
│   │   ├── detail.html
│   │   └── form.html
│   ├── sales/
│   │   ├── list.html
│   │   └── form.html
│   ├── inventory/
│   │   └── index.html
│   └── reports/
│       └── index.html
│
├── static/
│   ├── css/style.css
│   └── js/main.js
│
└── requirements.txt
```

---

## 🛠️ التقنيات المستخدمة

| التقنية | الاستخدام |
|---|---|
| Python 3.11+ | اللغة الأساسية |
| Flask | الإطار (Framework) |
| SQLAlchemy | ORM للقاعدة |
| SQLite | قاعدة البيانات (بسيطة ومحمولة) |
| Jinja2 | قوالب HTML |
| Bootstrap 5 (RTL) | واجهة المستخدم |
| Chart.js | رسوم بيانية بسيطة |

---

## 📋 مراحل التنفيذ

### المرحلة 1 — الأساس
- [x] إعداد Flask + SQLAlchemy
- [x] بناء الـ Models
- [x] Dashboard مع الأرقام الكبيرة

### المرحلة 2 — المصنع
- [x] إضافة فواتير الشراء
- [x] تسجيل المدفوعات للمصنع
- [x] عرض الديون للمصنع

### المرحلة 3 — الزبائن والمبيعات
- [x] إدارة الزبائن CRUD
- [x] إضافة فواتير البيع
- [x] تسجيل مدفوعات الزبائن

### المرحلة 4 — المخزون والتقارير
- [x] تتبع المخزون تلقائياً
- [x] تقارير الديون
- [x] تقرير المبيعات بالتاريخ

---

## ⚡ نقاط مهمة في التصميم

1. **الدين يُحسب دائماً تلقائياً** — لا يُدخل يدوياً أبداً
2. **كل دفعة تُسجل في جدول Payment** — لضمان الشفافية الكاملة
3. **المخزون يتحدث تلقائياً** عند كل شراء أو بيع
4. **الكميات تدعم النوعين** (كيلو + عبوة) لكل منتج
5. **الواجهة بالعربية RTL** باستخدام Bootstrap RTL
6. **لا تسجيل دخول في النسخة الأولى** — يمكن إضافته لاحقاً

---

## 🚀 للبدء الفوري

```bash
pip install flask flask-sqlalchemy
python app.py
# افتح المتصفح على: http://localhost:5000
```

---

*الخطة مكتملة ✅ — جاهزة للتنفيذ فوراً*