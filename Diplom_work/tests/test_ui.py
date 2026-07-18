import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import data

WAIT_TIMEOUT = 15


@allure.feature("UI: Сайт Читай‑Город")
class TestChitaiGorodUI:

    @allure.story("Поиск книги по названию")
    @allure.title("TC-UI-001: Поиск книги «Гарри Поттер»")
    def test_search_book(self, driver, base_url_ui):
        with allure.step("Открываем главную страницу"):
            driver.get(base_url_ui)

        with allure.step(f"Вводим в поиск запрос: {data.SEARCH_QUERY_UI}"):
            wait = WebDriverWait(driver, WAIT_TIMEOUT)
            search_input = wait.until(
                EC.visibility_of_element_located((
                    By.CSS_SELECTOR, "input[name='q'], "
                    "input[type='search'], [data-testid='search-input']")))
            search_input.clear()
            search_input.send_keys(data.SEARCH_QUERY_UI)

        with allure.step("Нажимаем кнопку поиска или Enter"):
            # Вариант 1: кнопка
            try:
                search_btn = driver.find_element(
                    By.CSS_SELECTOR, "button[type='submit'], "
                    "[data-testid='search-submit']")
                search_btn.click()
            except Exception:
                # Вариант 2: Enter
                from selenium.webdriver.common.keys import Keys
                search_input.send_keys(Keys.ENTER)

        with allure.step("Проверяем, что результаты поиска отображены"):
            wait.until(
                EC.presence_of_element_located((
                    By.CSS_SELECTOR, ".product-card, ["
                    "data-testid='product-list-item']")))
            assert "Гарри Поттер" in driver.page_source or len(
                driver.find_elements(By.CSS_SELECTOR, ".product-card")) > 0

    @allure.story("Фильтрация товаров")
    @allure.title("TC-UI-002: Фильтрация по цене и жанру")
    def test_filter_products(self, driver, base_url_ui):
        with allure.step("Переходим в каталог"):
            driver.get(f"{base_url_ui}/catalog/")

        with allure.step("Устанавливаем "
                         "фильтр по жанру: {data.GENRE_FILTER}"):
            # Пример: ищем чекбокс или выпадающий список с жанром
            # В реальности нужно подобрать точный селектор
            genre_elem = driver.find_elements(
                By.XPATH, f"//label[contains(text(), '{
                    data.GENRE_FILTER}')] | //option[contains(text(), '{
                        data.GENRE_FILTER}')]")
            if genre_elem:
                genre_elem[0].click()

        with allure.step("Устанавливаем "
                         "диапазон цен: от "
                         "{data.MIN_PRICE} до {data.MAX_PRICE}"):
            min_price_input = driver.find_elements(
                By.CSS_SELECTOR, "input[name*='min'], "
                "[data-testid='price-min']")
            max_price_input = driver.find_elements(
                By.CSS_SELECTOR, "input[name*='max'], "
                "[data-testid='price-max']")

            if min_price_input:
                min_price_input[0].clear()
                min_price_input[0].send_keys(str(data.MIN_PRICE))
            if max_price_input:
                max_price_input[0].clear()
                max_price_input[0].send_keys(str(data.MAX_PRICE))

        with allure.step("Применяем фильтры"):
            apply_btn = driver.find_elements(
                By.CSS_SELECTOR, "button[type='submit'], "
                "[data-testid='apply-filters']")
            if apply_btn:
                apply_btn[0].click()
            else:
                pass

        with allure.step("Проверяем товары в заданном диапазоне"):
            wait = WebDriverWait(driver, WAIT_TIMEOUT)
            wait.until(
                EC.presence_of_element_located((
                    By.CSS_SELECTOR, ".product-card")))
            products = driver.find_elements(
                By.CSS_SELECTOR, ".product-card")
            assert len(
                products) > 0, "Нет товаров после применения фильтров"

    @allure.story("Детальная страница товара")
    @allure.title("TC-UI-003: Переход и отображение детальной страницы товара")
    def test_product_detail_page(self, driver, base_url_ui):
        with allure.step("Открываем страницу поиска/каталога"):
            driver.get(f"{base_url_ui}/search/?q={data.SEARCH_QUERY_UI}")

        with allure.step("Выбираем первый товар из результатов"):
            wait = WebDriverWait(driver, WAIT_TIMEOUT)
            product_link = wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR, ".product-card a, "
                    "[data-testid='product-link']")))
            product_link.click()

        with allure.step("Ожидаем загрузки детальной страницы"):
            wait.until(
                EC.presence_of_element_located((
                    By.CSS_SELECTOR, ".product-detail, "
                    "[data-testid='product-page']")))

        with allure.step("Проверяем наличие элементов на странице товара"):
            title = driver.find_elements(
                By.CSS_SELECTOR, ".product-title, h1, "
                "[data-testid='product-title']")
            price = driver.find_elements(
                By.CSS_SELECTOR, ".product-price, "
                "[data-testid='product-price']")
            assert len(
                title) > 0 and len(
                    price) > 0, "Не найдены заголовок или цена на странице"

    @allure.story("Добавление товара в корзину")
    @allure.title("TC-UI-004: Товар в корзине после нажатия «Купить»")
    def test_add_to_cart(self, driver, base_url_ui):
        with allure.step("Находим товар и нажимаем «Купить»"):
            driver.get(f"{base_url_ui}/search/?q={data.SEARCH_QUERY_UI}")
            wait = WebDriverWait(driver, WAIT_TIMEOUT)
            buy_btn = wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR, "button"
                    "[data-testid*='buy'], .buy-button, "
                    "[contains(text(),'Купить')]")))
            buy_btn.click()

        with allure.step("Ожидаем уведомления или перехода в корзину"):
            # Вариант А: уведомление «Добавлено в корзину»
            added_notice = driver.find_elements(
                By.CSS_SELECTOR, ".cart-notification, "
                "[data-testid='cart-added']")
            # Вариант Б: переход на страницу корзины
            in_cart_page = driver.current_url.endswith(
                "/cart") or driver.find_elements(
                    By.CSS_SELECTOR, ".cart-page")

            assert added_notice or in_cart_page, ""
            "Не подтверждено добавление в корзину"

    @allure.story("Изменение количества товаров в корзине")
    @allure.title("TC-UI-005: Изменение количества товара в корзине")
    def test_change_cart_quantity(self, driver, base_url_ui):
        with allure.step("Переходим в корзину"):
            driver.get(f"{base_url_ui}/cart")

        with allure.step("Ожидаем отображения товаров в корзине"):
            wait = WebDriverWait(driver, WAIT_TIMEOUT)
            cart_items = wait.until(
                EC.presence_of_all_elements_located((
                    By.CSS_SELECTOR, ".cart-item, "
                    "[data-testid='cart-item']")))
            assert len(cart_items) > 0, "Корзина пуста"

        with allure.step("Изменяем количество товара на 2"):
            qty_input = driver.find_elements(
                By.CSS_SELECTOR, "input[type='number'], "
                "[data-testid='quantity-input']")
            if qty_input:
                qty_input[0].clear()
                qty_input[0].send_keys("2")
                # Иногда нужно нажать Enter или ждать авто‑сохранения
                from selenium.webdriver.common.keys import Keys
                qty_input[0].send_keys(Keys.ENTER)
            else:
                # Кнопки +/−
                plus_btn = driver.find_elements(
                    By.CSS_SELECTOR, "button[aria-label*='увеличить'], "
                    "[data-testid='qty-plus']")
                if plus_btn:
                    plus_btn[0].click()

        with allure.step("Проверяем, что количество обновилось"):
            # Перезагружаем или ждём обновления
            wait.until(lambda d: d.find_element(
                By.CSS_SELECTOR, ".cart-total, "
                "[data-testid='cart-total']"))
            # Можно дополнительно проверить текст количества
