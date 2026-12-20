"""
Full Coverage Test — قهوة اليمن
Final Fix: JS click everywhere + scroll into view
"""
import time
import random
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

BASE = "http://127.0.0.1:5000"
passed = 0
failed = 0
errors = []

def p(a=0.4, b=0.9): time.sleep(random.uniform(a, b))

def typ(el, text):
    el.clear()
    for ch in text:
        el.send_keys(ch)
        time.sleep(random.uniform(0.05, 0.11))

def js_click(driver, el):
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
    time.sleep(0.3)
    driver.execute_script("arguments[0].click();", el)

def get_driver():
    opts = Options()
    opts.add_argument("--window-size=1400,900")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    service = Service(ChromeDriverManager().install())
    d = webdriver.Chrome(service=service, options=opts)
    d.implicitly_wait(6)
    return d

def run(name, fn, driver):
    global passed, failed
    try:
        fn(driver)
        print(f"✅ {name}")
        passed += 1
    except Exception as e:
        msg = str(e).split('\n')[0][:100]
        print(f"❌ {name}: {msg}")
        errors.append(f"{name}: {msg}")
        failed += 1
        try: driver.save_screenshot(f"fail_{name[:25].replace(' ','_')}.png")
        except: pass

def no500(driver, url):
    driver.get(BASE + url)
    p(0.5, 0.8)
    body = driver.find_element(By.TAG_NAME, "body").text
    assert "Internal Server Error" not in body, f"500 في {url}"
    assert "UndefinedError" not in body, f"UndefinedError في {url}"

# ── 01 ──
def test_all_pages_200(driver):
    for url in ["/", "/factory/orders", "/factory/debt", "/factory/products",
                "/customers/", "/sales/", "/inventory/", "/reports/", "/payments/",
                "/sales/new", "/factory/orders/new", "/factory/products/new", "/customers/new"]:
        no500(driver, url)

# ── 02 ──
def test_pages_show_content(driver):
    driver.get(BASE + "/"); p()
    assert "stat-card" in driver.page_source
    driver.get(BASE + "/customers/"); p()
    assert "زبون" in driver.page_source or "customer-card" in driver.page_source
    driver.get(BASE + "/factory/products"); p()
    assert "قهوة" in driver.page_source or "بون" in driver.page_source or "product-card" in driver.page_source
    driver.get(BASE + "/sales/"); p()
    assert "table-warm" in driver.page_source
    driver.get(BASE + "/factory/orders"); p()
    assert "table-warm" in driver.page_source

# ── 03 ──
def test_lyd_shown(driver):
    for url in ["/", "/factory/orders", "/factory/debt",
                "/customers/", "/sales/", "/reports/", "/payments/"]:
        driver.get(BASE + url); p(0.3, 0.6)
        assert "LYD" in driver.page_source or "د.ل" in driver.page_source, f"LYD غير موجودة في {url}"

# ── 04 ──
def test_factory_name(driver):
    driver.get(BASE + "/"); p()
    assert "قهوة اليمن" in driver.page_source

# ── 05 ──
def test_reports_all_filters(driver):
    no500(driver, "/reports/")
    driver.get(BASE + "/reports/"); p(0.6, 1.0)
    hrefs = driver.execute_script(
        "return Array.from(document.querySelectorAll('a.quick-range')).map(a=>a.href);"
    )
    assert len(hrefs) >= 3, f"أزرار quick-range غير موجودة ({len(hrefs)})"
    for href in hrefs:
        driver.get(href); p(0.5, 0.9)
        body = driver.find_element(By.TAG_NAME, "body").text
        assert "Internal Server Error" not in body
        assert "today_minus" not in body
    driver.get(BASE + "/reports/"); p(0.6, 1.0)
    driver.execute_script(
        "document.querySelector('[name=date_from]').value='2024-01-01';"
        "document.querySelector('[name=date_to]').value='2025-12-31';"
    )
    btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
    js_click(driver, btn)
    p(0.8, 1.2)
    assert "Internal Server Error" not in driver.find_element(By.TAG_NAME, "body").text

# ── 06 ──
def test_inventory_content(driver):
    no500(driver, "/inventory/")
    driver.get(BASE + "/inventory/"); p()
    assert "المخزون" in driver.page_source

# ── 07 — FIXED: JS click + scroll ──
def test_sale_empty_paid(driver):
    driver.get(BASE + "/sales/new"); p()
    try:
        cust_sel = Select(driver.find_element(By.ID, "sel-customer"))
        if len(cust_sel.options) < 2: return
        cust_sel.select_by_index(1); p(0.3, 0.5)

        prod_sel = Select(driver.find_element(By.ID, "sel-product"))
        if len(prod_sel.options) < 2: return
        prod_sel.select_by_index(1); p(0.3, 0.5)

        qty = driver.find_element(By.ID, "inp-qty")
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", qty)
        typ(qty, "1"); p(0.2, 0.3)

        price = driver.find_element(By.ID, "inp-price")
        if not price.get_attribute("value"):
            typ(price, "10")
        p(0.2, 0.3)

        # Leave amount_paid empty
        paid = driver.find_element(By.ID, "inp-paid")
        paid.clear(); p(0.2, 0.3)

        # Use JS click on submit
        btn = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        js_click(driver, btn)
        p(1.0, 1.5)

        body = driver.find_element(By.TAG_NAME, "body").text
        assert "Internal Server Error" not in body, "500 عند amount_paid فارغ!"
        assert "ValueError" not in body, "ValueError عند amount_paid فارغ!"
    except Exception as e:
        raise e

# ── 08 ──
def test_customer_detail(driver):
    driver.get(BASE + "/customers/"); p()
    href = driver.execute_script(
        "const a=document.querySelector('.customer-card')?.closest('a'); return a?a.href:null;"
    )
    if not href: return
    driver.get(href); p()
    assert "Internal Server Error" not in driver.page_source
    assert "LYD" in driver.page_source

# ── 09 ──
def test_factory_order_detail(driver):
    driver.get(BASE + "/factory/orders"); p()
    source = driver.page_source
    match = re.search(r'/factory/orders/([0-9]+)', source)
    if not match:
        return  # no orders
    order_id = match.group(1)
    driver.get(BASE + f"/factory/orders/{order_id}"); p()
    assert "Internal Server Error" not in driver.page_source
    assert "LYD" in driver.page_source

# ── 10 ──
def test_payments_pages(driver):
    no500(driver, "/payments/")
    no500(driver, "/payments/?type=to_factory")
    no500(driver, "/payments/?type=from_customer")
    no500(driver, "/payments/?page=1")

# ════════════════════════════════════════════════
if __name__ == "__main__":
    print("\n" + "═"*60)
    print("  🔍 قهوة اليمن — Full Coverage Test Suite")
    print("═"*60 + "\n")

    driver = get_driver()
    driver.maximize_window()

    run("01 — كل الصفحات 200 OK",           test_all_pages_200,         driver)
    run("02 — الصفحات تعرض محتوى",           test_pages_show_content,    driver)
    run("03 — LYD تظهر في الصفحات",          test_lyd_shown,             driver)
    run("04 — اسم قهوة اليمن صحيح",          test_factory_name,          driver)
    run("05 — reports بدون 500",              test_reports_all_filters,   driver)
    run("06 — المخزون يعرض محتوى",            test_inventory_content,     driver)
    run("07 — amount_paid فارغ لا يسبب 500",  test_sale_empty_paid,       driver)
    run("08 — تفاصيل الزبون تعمل",            test_customer_detail,       driver)
    run("09 — تفاصيل فاتورة المصنع تعمل",    test_factory_order_detail,  driver)
    run("10 — payments tabs بدون 500",        test_payments_pages,        driver)

    print("\n" + "═"*60)
    print(f"  النتيجة: {passed} نجح ✅  |  {failed} فشل ❌")
    if errors:
        print("\n  الأخطاء:")
        for e in errors: print(f"  • {e}")
    print("═"*60 + "\n")

    time.sleep(2)
    driver.quit()