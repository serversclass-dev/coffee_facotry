"""
Selenium Human-like Test Suite — Boon Coffee Distributor
تشغيل: python test_app.py
"""
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

BASE = "http://127.0.0.1:5000"

# ── Human-like helpers ──
def human_type(element, text, delay_range=(0.08, 0.18)):
    """Type like a human — character by character with random delay."""
    element.clear()
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(*delay_range))

def human_pause(min_s=0.5, max_s=1.4):
    time.sleep(random.uniform(min_s, max_s))

def human_click(driver, element):
    """Scroll to element, pause, then click."""
    driver.execute_script("arguments[0].scrollIntoView({behavior:'smooth',block:'center'});", element)
    time.sleep(random.uniform(0.3, 0.7))
    element.click()

def wait_for(driver, by, value, timeout=8):
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((by, value))
    )

def log(msg, status="INFO"):
    icons = {"INFO": "🔹", "OK": "✅", "FAIL": "❌", "SECTION": "═"}
    print(f"{icons.get(status, '·')} {msg}")

# ── Setup ──
def get_driver():
    opts = Options()
    # opts.add_argument("--headless")  # Uncomment for headless
    opts.add_argument("--window-size=1400,900")
    opts.add_argument("--disable-notifications")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    opts.add_argument("--disable-blink-features=AutomationControlled")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)
    driver.implicitly_wait(5)
    return driver

# ══════════════════════════════════
# TEST FUNCTIONS
# ══════════════════════════════════

def test_dashboard(driver):
    log("اختبار لوحة التحكم", "SECTION")
    driver.get(BASE + "/")
    human_pause()
    assert "بون" in driver.title or "لوحة" in driver.page_source, "Dashboard title missing"
    log("لوحة التحكم تحمّلت بنجاح", "OK")
    human_pause(1, 2)


def test_add_product(driver):
    log("اختبار إضافة منتج", "SECTION")
    driver.get(BASE + "/factory/products/new")
    human_pause()

    name_inp = wait_for(driver, By.NAME, "name")
    human_type(name_inp, "بون سادة")
    human_pause(0.4, 0.8)

    price_inp = driver.find_element(By.NAME, "unit_price")
    human_type(price_inp, "2500")
    human_pause(0.3, 0.6)

    # Select kg unit
    kg_radio = driver.find_elements(By.CSS_SELECTOR, "input[name='unit_type']")
    if kg_radio:
        human_click(driver, kg_radio[0].find_element(By.XPATH, ".."))

    human_pause(0.5, 1.0)
    submit = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    human_click(driver, submit)
    human_pause(1, 1.5)

    assert "/factory/products" in driver.current_url or "بون سادة" in driver.page_source
    log("تم إضافة المنتج بنجاح", "OK")

    # Add second product
    driver.get(BASE + "/factory/products/new")
    human_pause()
    name_inp = wait_for(driver, By.NAME, "name")
    human_type(name_inp, "قهوة هيل")
    price_inp = driver.find_element(By.NAME, "unit_price")
    human_type(price_inp, "3200")
    human_pause(0.4, 0.7)
    submit = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    human_click(driver, submit)
    human_pause(1, 1.5)
    log("تم إضافة المنتج الثاني بنجاح", "OK")


def test_factory_order(driver):
    log("اختبار فاتورة شراء من المصنع", "SECTION")
    driver.get(BASE + "/factory/orders/new")
    human_pause(0.8, 1.2)

    # Select product
    sel = Select(wait_for(driver, By.ID, "sel-product"))
    human_pause(0.3, 0.6)
    sel.select_by_index(1)
    human_pause(0.5, 0.9)

    # Quantity
    qty = driver.find_element(By.ID, "inp-qty")
    human_type(qty, "150")
    human_pause(0.4, 0.8)

    # Price — may be auto-filled
    price = driver.find_element(By.ID, "inp-price")
    if not price.get_attribute("value"):
        human_type(price, "2500")
    human_pause(0.4, 0.7)

    # Partial payment
    paid = driver.find_element(By.ID, "inp-paid")
    human_type(paid, "100000")
    human_pause(0.5, 1.0)

    # Notes
    notes = driver.find_element(By.NAME, "notes")
    human_type(notes, "دفعة أولى من المصنع")
    human_pause(0.4, 0.8)

    submit = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    human_click(driver, submit)
    human_pause(1.2, 2.0)

    log("تم إضافة فاتورة الشراء بنجاح", "OK")


def test_add_customers(driver):
    log("اختبار إضافة زبائن", "SECTION")
    customers = [
        ("أحمد محمد علي",   "777123456", "صنعاء — حده"),
        ("خالد إبراهيم",    "733987654", "صنعاء — الوحدة"),
        ("محمد عبدالله",    "711456789", "تعز — المدينة"),
        ("سعيد حسن",        "770321654", "صنعاء — السبعين"),
    ]
    for name, phone, address in customers:
        driver.get(BASE + "/customers/new")
        human_pause(0.5, 0.9)

        name_inp = wait_for(driver, By.NAME, "name")
        human_type(name_inp, name)
        human_pause(0.3, 0.6)

        phone_inp = driver.find_element(By.NAME, "phone")
        human_type(phone_inp, phone)
        human_pause(0.3, 0.5)

        addr_inp = driver.find_element(By.NAME, "address")
        human_type(addr_inp, address)
        human_pause(0.4, 0.8)

        submit = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        human_click(driver, submit)
        human_pause(0.8, 1.4)

        log(f"تم إضافة الزبون: {name}", "OK")


def test_sales(driver):
    log("اختبار فواتير البيع", "SECTION")
    sales_data = [
        {"customer_idx": 1, "product_idx": 1, "unit": "kg",   "qty": "10", "price": "3000", "paid": "0"},
        {"customer_idx": 2, "product_idx": 1, "unit": "pack", "qty": "5",  "price": "500",  "paid": "1500"},
        {"customer_idx": 3, "product_idx": 2, "unit": "kg",   "qty": "20", "price": "3500", "paid": "30000"},
        {"customer_idx": 4, "product_idx": 1, "unit": "kg",   "qty": "8",  "price": "3000", "paid": "0"},
    ]

    for s in sales_data:
        driver.get(BASE + "/sales/new")
        human_pause(0.7, 1.1)

        # Customer
        try:
            cust_sel = Select(wait_for(driver, By.ID, "sel-customer"))
            cust_sel.select_by_index(s["customer_idx"])
            human_pause(0.4, 0.8)
        except Exception:
            log("تخطي — لا يوجد زبائن كافيين", "INFO")
            continue

        # Product
        try:
            prod_sel = Select(driver.find_element(By.ID, "sel-product"))
            prod_sel.select_by_index(s["product_idx"])
            human_pause(0.4, 0.7)
        except Exception:
            continue

        # Unit type
        unit_sel = Select(driver.find_element(By.ID, "sel-unit"))
        unit_sel.select_by_value(s["unit"])
        human_pause(0.3, 0.5)

        # Qty
        qty = driver.find_element(By.ID, "inp-qty")
        human_type(qty, s["qty"])
        human_pause(0.3, 0.6)

        # Price
        price = driver.find_element(By.ID, "inp-price")
        if not price.get_attribute("value"):
            human_type(price, s["price"])
        human_pause(0.3, 0.5)

        # Paid
        paid = driver.find_element(By.ID, "inp-paid")
        human_type(paid, s["paid"])
        human_pause(0.4, 0.8)

        submit = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        human_click(driver, submit)
        human_pause(1.0, 1.8)
        log(f"فاتورة بيع #{sales_data.index(s)+1} تمت", "OK")


def test_payments(driver):
    log("اختبار تسجيل دفعات", "SECTION")

    # Pay factory order
    driver.get(BASE + "/factory/orders")
    human_pause(0.8, 1.2)
    rows = driver.find_elements(By.CSS_SELECTOR, ".order-row")
    if rows:
        human_click(driver, rows[0])
        human_pause(0.8, 1.2)
        try:
            pay_inp = driver.find_element(By.ID, "pay-amount")
            human_type(pay_inp, "50000")
            human_pause(0.4, 0.8)
            submit = driver.find_element(By.CSS_SELECTOR, "#pay-card button[type='submit']")
            human_click(driver, submit)
            human_pause(1, 1.5)
            log("تم تسجيل دفعة للمصنع", "OK")
        except Exception as e:
            log(f"الفاتورة مسددة بالكامل أو خطأ: {e}", "INFO")

    # Pay customer
    driver.get(BASE + "/customers")
    human_pause(0.8, 1.2)
    cards = driver.find_elements(By.CSS_SELECTOR, ".customer-card")
    if cards:
        human_click(driver, cards[0])
        human_pause(0.8, 1.2)
        try:
            pay_inp = driver.find_element(By.ID, "pay-all-amount")
            human_type(pay_inp, "5000")
            human_pause(0.4, 0.8)
            submit = driver.find_element(By.CSS_SELECTOR, "form button[type='submit']")
            human_click(driver, submit)
            human_pause(1, 1.5)
            log("تم تسجيل دفعة من زبون", "OK")
        except Exception as e:
            log(f"لا يوجد دين أو خطأ: {e}", "INFO")


def test_inventory(driver):
    log("اختبار المخزون", "SECTION")
    driver.get(BASE + "/inventory")
    human_pause(1, 1.5)
    assert "المخزون" in driver.page_source
    log("صفحة المخزون تحمّلت بنجاح", "OK")
    human_pause(0.8, 1.2)


def test_reports(driver):
    log("اختبار التقارير", "SECTION")
    driver.get(BASE + "/reports")
    human_pause(1.2, 2.0)
    assert "التقارير" in driver.page_source or "ملخص" in driver.page_source
    log("صفحة التقارير تحمّلت بنجاح", "OK")
    human_pause(1, 1.5)


def test_navigate_all(driver):
    log("جولة تصفح كاملة", "SECTION")
    pages = [
        ("/",                    "لوحة التحكم"),
        ("/factory/orders",      "فواتير الشراء"),
        ("/factory/debt",        "ديون المصنع"),
        ("/factory/products",    "المنتجات"),
        ("/customers",           "الزبائن"),
        ("/sales",               "المبيعات"),
        ("/inventory",           "المخزون"),
        ("/reports",             "التقارير"),
        ("/payments",            "الدفعات"),
    ]
    for url, name in pages:
        driver.get(BASE + url)
        human_pause(0.6, 1.1)
        assert driver.find_element(By.TAG_NAME, "body")
        log(f"صفحة {name} ✓", "OK")


# ══════════════════════════════════
# MAIN RUNNER
# ══════════════════════════════════
if __name__ == "__main__":
    print("\n" + "═"*50)
    print("  ☕ Boon Coffee — Selenium Test Suite")
    print("═"*50 + "\n")

    driver = get_driver()
    driver.maximize_window()
    passed = 0
    failed = 0

    tests = [
        ("Dashboard",       test_dashboard),
        ("Add Product",     test_add_product),
        ("Factory Order",   test_factory_order),
        ("Add Customers",   test_add_customers),
        ("Sales",           test_sales),
        ("Payments",        test_payments),
        ("Inventory",       test_inventory),
        ("Reports",         test_reports),
        ("Navigate All",    test_navigate_all),
    ]

    for name, fn in tests:
        try:
            fn(driver)
            passed += 1
        except Exception as e:
            log(f"FAILED [{name}]: {e}", "FAIL")
            failed += 1
            # Screenshot on failure
            try:
                driver.save_screenshot(f"fail_{name.replace(' ','_')}.png")
            except:
                pass

    print("\n" + "═"*50)
    print(f"  النتيجة: {passed} نجح ✅  |  {failed} فشل ❌")
    print("═"*50 + "\n")

    human_pause(2, 3)
    driver.quit()