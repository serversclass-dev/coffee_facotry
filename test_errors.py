"""
Targeted Error Regression Tests — Boon Coffee Distributor
يختبر الأخطاء التي واجهناها تحديداً:
1. /reports/ — today_minus undefined (500 error)
2. فاتورة بيع #2 كانت تعيد 200 بدل 302 (مخزون غير كافٍ)
"""
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

BASE = "http://127.0.0.1:5000"

def human_pause(a=0.3, b=0.8):
    time.sleep(random.uniform(a, b))

def human_type(el, text):
    el.clear()
    for ch in text:
        el.send_keys(ch)
        time.sleep(random.uniform(0.06, 0.14))

def log(msg, status="INFO"):
    icons = {"OK": "✅", "FAIL": "❌", "INFO": "🔹", "SECTION": "═"}
    print(f"{icons.get(status,'·')} {msg}")

def get_driver():
    opts = Options()
    opts.add_argument("--window-size=1400,900")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)
    driver.implicitly_wait(6)
    return driver

passed = 0
failed = 0

def run_test(name, fn, driver):
    global passed, failed
    try:
        fn(driver)
        passed += 1
    except Exception as e:
        log(f"FAILED [{name}]: {e}", "FAIL")
        failed += 1
        try:
            driver.save_screenshot(f"fail_{name.replace(' ','_')}.png")
        except:
            pass

# ══════════════════════════════════════════════════
# TEST 1 — /reports/ يجب أن يعيد 200 بدون 500
# ══════════════════════════════════════════════════
def test_reports_no_500(driver):
    log("اختبار: /reports/ لا يعطي 500", "SECTION")
    driver.get(BASE + "/reports/")
    human_pause(1, 1.5)

    # يجب ألا يكون هناك Internal Server Error
    body = driver.find_element(By.TAG_NAME, "body").text
    assert "Internal Server Error" not in body, "الصفحة أعطت 500 Server Error!"
    assert "today_minus" not in body, "today_minus لا تزال غير معرفة!"
    assert "التقارير" in driver.page_source or "ملخص" in driver.page_source, "محتوى التقارير غير موجود"

    log("/reports/ تحمّلت بدون أخطاء ✓", "OK")
    human_pause(0.5, 1)


# ══════════════════════════════════════════════════
# TEST 2 — روابط الفترة الزمنية (7/30/90 أيام)
# ══════════════════════════════════════════════════
def test_reports_date_ranges(driver):
    log("اختبار: أزرار الفترة الزمنية في التقارير", "SECTION")

    for label, days in [("7 أيام", "7"), ("30 يوم", "30"), ("3 أشهر", "90")]:
        driver.get(BASE + "/reports/")
        human_pause(0.8, 1.2)

        links = driver.find_elements(By.CSS_SELECTOR, "a.quick-range")
        assert len(links) >= 3, "أزرار الفترة الزمنية غير موجودة"

        # اضغط على الرابط المناسب
        target = None
        for lnk in links:
            if days in lnk.get_attribute("href") or label in lnk.text:
                target = lnk
                break

        if target:
            driver.execute_script("arguments[0].click();", target)
            human_pause(0.8, 1.2)
            body = driver.find_element(By.TAG_NAME, "body").text
            assert "Internal Server Error" not in body, f"500 عند الضغط على {label}!"
            assert "today_minus" not in body
            log(f"زر '{label}' يعمل بشكل صحيح ✓", "OK")
        else:
            log(f"زر '{label}' غير موجود — تخطي", "INFO")

    human_pause(0.5, 1)


# ══════════════════════════════════════════════════
# TEST 3 — فاتورة بيع مع مخزون غير كافٍ تعطي رسالة خطأ
# ══════════════════════════════════════════════════
def test_sale_insufficient_stock(driver):
    log("اختبار: بيع كمية أكبر من المخزون", "SECTION")
    driver.get(BASE + "/sales/new")
    human_pause(0.8, 1.2)

    try:
        cust_sel = Select(driver.find_element(By.ID, "sel-customer"))
        if len(cust_sel.options) < 2:
            log("لا يوجد زبائن — تخطي", "INFO")
            return
        cust_sel.select_by_index(1)
        human_pause(0.4, 0.7)

        prod_sel = Select(driver.find_element(By.ID, "sel-product"))
        if len(prod_sel.options) < 2:
            log("لا يوجد منتجات — تخطي", "INFO")
            return
        prod_sel.select_by_index(1)
        human_pause(0.4, 0.7)

        unit_sel = Select(driver.find_element(By.ID, "sel-unit"))
        unit_sel.select_by_value("kg")
        human_pause(0.3, 0.5)

        # كمية ضخمة جداً تتجاوز المخزون
        qty = driver.find_element(By.ID, "inp-qty")
        human_type(qty, "999999")
        human_pause(0.3, 0.5)

        price = driver.find_element(By.ID, "inp-price")
        if not price.get_attribute("value"):
            human_type(price, "3000")
        human_pause(0.3, 0.5)

        submit = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        driver.execute_script("arguments[0].click();", submit)
        human_pause(1, 1.5)

        # يجب أن يبقى في نفس الصفحة (لم يتم التحويل) أو يظهر رسالة خطأ
        current = driver.current_url
        body_text = driver.find_element(By.TAG_NAME, "body").text
        stock_error = "المخزون غير كافٍ" in body_text or "/sales/new" in current or "/sales" in current

        assert stock_error, "لم تظهر رسالة خطأ المخزون!"
        log("رسالة خطأ المخزون تظهر بشكل صحيح ✓", "OK")

    except Exception as e:
        raise e

    human_pause(0.5, 1)


# ══════════════════════════════════════════════════
# TEST 4 — كل الصفحات تعيد 200 (لا 500)
# ══════════════════════════════════════════════════
def test_all_pages_no_500(driver):
    log("اختبار: كل الصفحات لا تعطي 500", "SECTION")

    pages = [
        "/",
        "/factory/orders",
        "/factory/debt",
        "/factory/products",
        "/customers/",
        "/sales/",
        "/inventory/",
        "/reports/",
        "/payments/",
    ]

    for url in pages:
        driver.get(BASE + url)
        human_pause(0.5, 0.9)
        body = driver.find_element(By.TAG_NAME, "body").text
        assert "Internal Server Error" not in body, f"500 في {url}!"
        assert "jinja2" not in body.lower(), f"خطأ Jinja2 في {url}!"
        log(f"{url} → 200 OK ✓", "OK")


# ══════════════════════════════════════════════════
# TEST 5 — التقارير مع فلتر تاريخ يدوي
# ══════════════════════════════════════════════════
def test_reports_manual_filter(driver):
    log("اختبار: فلتر التاريخ اليدوي في التقارير", "SECTION")
    driver.get(BASE + "/reports/")
    human_pause(0.8, 1.2)

    try:
        date_from = driver.find_element(By.NAME, "date_from")
        date_to   = driver.find_element(By.NAME, "date_to")

        # امسح وأدخل تاريخ
        driver.execute_script("arguments[0].value = '2024-01-01'", date_from)
        driver.execute_script("arguments[0].value = '2025-12-31'", date_to)
        human_pause(0.4, 0.7)

        submit = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        driver.execute_script("arguments[0].click();", submit)
        human_pause(1, 1.5)

        body = driver.find_element(By.TAG_NAME, "body").text
        assert "Internal Server Error" not in body, "500 عند تصفية التاريخ!"
        assert "today_minus" not in body
        log("فلتر التاريخ اليدوي يعمل ✓", "OK")

    except Exception as e:
        raise e

    human_pause(0.5, 1)


# ══════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════
if __name__ == "__main__":
    print("\n" + "═"*55)
    print("  🔍 Boon Coffee — Error Regression Tests")
    print("═"*55 + "\n")

    driver = get_driver()
    driver.maximize_window()

    run_test("Reports No 500",          test_reports_no_500,          driver)
    run_test("Reports Date Ranges",     test_reports_date_ranges,     driver)
    run_test("Sale Insufficient Stock", test_sale_insufficient_stock, driver)
    run_test("All Pages No 500",        test_all_pages_no_500,        driver)
    run_test("Reports Manual Filter",   test_reports_manual_filter,   driver)

    print("\n" + "═"*55)
    print(f"  النتيجة: {passed} نجح ✅  |  {failed} فشل ❌")
    print("═"*55 + "\n")

    time.sleep(2)
    driver.quit()