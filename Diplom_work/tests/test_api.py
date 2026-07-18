import allure
from config import data
from tests.conftest import do_get, do_post


@allure.feature("API: Книги и корзина")
class TestBooksApi:

    @allure.story("Поиск книги по названию")
    @allure.title("TC-API-001: Поиск книги «Мастер и Маргарита»")
    def test_search_book_by_title(self, base_url, valid_headers):
        endpoint = "/books"
        params = {"query": data.SEARCH_QUERY}

        with allure.step("Отправляем GET-запрос на поиск книги"):
            resp = do_get(
                base_url, endpoint, params=params, headers=valid_headers)

        with allure.step("Проверяем статус код и наличие результатов"):
            assert resp.status_code == 200
            body = resp.json()
            # Можно усилить проверку под реальную схему ответа
            assert isinstance(body, (list, dict))

    @allure.story("Добавление книги в корзину")
    @allure.title("TC-API-002: Добавление книги в корзину")
    def test_add_book_to_cart(self, base_url, valid_headers):
        endpoint = "/cart"
        payload = {
            "product_id": data.PRODUCT_ID_EXAMPLE,
            "quantity": 1,
        }

        with allure.step("Отправляем POST-запрос для добавления в корзину"):
            resp = do_post(
                base_url, endpoint, payload=payload, headers=valid_headers)

        with allure.step("Проверяем успешный ответ и содержимое корзины"):
            assert resp.status_code in (200, 201)
            body = resp.json()
            assert body.get("success") is True or "cart" in body

    @allure.story("Авторизация и права доступа")
    @allure.title("TC-API-003: Запрос с неверным токеном авторизации")
    def test_request_with_invalid_token(self, base_url, invalid_auth_headers):
        endpoint = "/books"

        with allure.step("Отправляем запрос с неверным токеном"):
            resp = do_get(base_url, endpoint, headers=invalid_auth_headers)

        with allure.step("Ожидаем ошибку авторизации (401)"):
            assert resp.status_code == 401

    @allure.story("Обработка несуществующих ресурсов")
    @allure.title("TC-API-004: Запрос несуществующего товара")
    def test_get_nonexistent_product(self, base_url, valid_headers):
        endpoint = f"/products/{data.NONEXISTENT_PRODUCT_ID}"

        with allure.step(f"Запрашиваем несуществующий товар с ID={
                data.NONEXISTENT_PRODUCT_ID}"):
            resp = do_get(base_url, endpoint, headers=valid_headers)

        with allure.step(
                "Ожидаем 404 или другую корректную ошибку для несуществующего "
                "ресурса"):
            assert resp.status_code == 404

    @allure.story("Валидация входных данных")
    @allure.title(
        "TC-API-005: Некорректный формат данных (строка вместо числа)")
    def test_invalid_quantity_format(self, base_url, valid_headers):
        endpoint = "/cart"
        payload = {
            "product_id": data.PRODUCT_ID_EXAMPLE,
            "quantity": data.QUANTITY_STRING,  # строка "abc" вместо числа
        }

        with allure.step("Отправляем запрос с некорректным форматом quantity"):
            resp = do_post(
                base_url, endpoint, payload=payload, headers=valid_headers)

        with allure.step("Ожидаем ошибку валидации (400)"):
            assert resp.status_code == 400
