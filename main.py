import json
import time
from selenium import webdriver
from selenium.common import WebDriverException
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
import data

# no modificar
def retrieve_phone_code(driver) -> str:
    """Este código devuelve un número de confirmación de teléfono y lo devuelve como un string.
    Utilízalo cuando la aplicación espere el código de confirmación para pasarlo a tus pruebas.
    El código de confirmación del teléfono solo se puede obtener después de haber solicitado el código en tu aplicación."""

    code = None
    for i in range(10):
        try:
            logs = [log["message"] for log in driver.get_log('performance') if log.get("message")
                    and 'api/v1/number?number' in log.get("message")]
            for log in reversed(logs):
                message_data = json.loads(log)["message"]
                body = driver.execute_cdp_cmd('Network.getResponseBody',
                                                  {'requestId': message_data["params"]["requestId"]})
                code = ''.join([x for x in body['body'] if x.isdigit()])
        except WebDriverException:
            time.sleep(1)
            continue
        if not code:
            raise Exception("No se encontró el código de confirmación del teléfono.\n"
                            "Utiliza 'retrieve_phone_code' solo después de haber solicitado el código en tu aplicación.")
        return code

class UrbanRoutesPage:
    from_field = (By.ID, 'from')
    to_field = (By.ID, 'to')
    order_taxi_button = (
        By.XPATH,
        "//button[contains(., 'Pedir') or contains(., 'taxi') or contains(., 'Taxi')]"
    )
    comfort_tariff_card = (
        By.XPATH,
        "//*[contains(@class, 'tcard')][.//*[normalize-space(text())='Comfort'] or .//img[contains(@src, 'comfort')]]"
    )
    payment_method_button = (By.CSS_SELECTOR, '.pp-button.filled')
    add_card_option = (By.XPATH, '//div[@class="pp-title"][text()="Agregar tarjeta"]')
    card_number_field = (By.ID, 'number')
    card_code_field = (By.CSS_SELECTOR, '.card-code-input input.card-input')
    card_wrapper = (By.CSS_SELECTOR, '.card-wrapper')
    add_card_submit_button = (By.CSS_SELECTOR, '.pp-buttons button[type="submit"]')
    close_payment_modal_button = (By.CSS_SELECTOR, '.payment-picker .close-button')
    payment_method_label = (By.CSS_SELECTOR, '.pp-value-text')
    phone_button = (By.CSS_SELECTOR, '.np-button')
    phone_input = (By.ID, 'phone')
    phone_next_button = (By.CSS_SELECTOR, '.full')
    sms_code_input = (By.ID, 'code')
    sms_confirm_button = (By.XPATH, "//button[text()='Confirmar']")
    phone_value_label = (By.CSS_SELECTOR, '.np-text')
    comment_field = (By.ID, 'comment')
    blanket_and_tissues_switch = (
        By.CSS_SELECTOR,
        ".reqs-body .r-sw-container:first-child .switch .slider"
    )
    blanket_and_tissues_checkbox = (
        By.CSS_SELECTOR,
        ".reqs-body .r-sw-container:first-child .switch input[type='checkbox']"
    )
    ice_cream_plus_button = (
        By.CSS_SELECTOR,
        ".reqs-body .counter-plus"
    )
    ice_cream_counter_value = (
        By.CSS_SELECTOR,
        ".reqs-body .counter-value"
    )
    smart_button = (By.CSS_SELECTOR, ".smart-button-wrapper button.smart-button")
    car_search_modal_title = (
        By.XPATH,
        "//*[contains(text(), 'Buscar automóvil')]"
    )
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    def scroll_into_view(self, locator):
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        return element

    def set_from(self, from_address):
        WebDriverWait(self.driver, 10).until(
            expected_conditions.visibility_of_element_located(self.from_field)
        ).send_keys(from_address)

    def set_to(self, to_address):
        self.driver.find_element(*self.to_field).send_keys(to_address)

    def get_from(self):
        return self.driver.find_element(*self.from_field).get_property('value')

    def get_to(self):
        return self.driver.find_element(*self.to_field).get_property('value')

    def set_route(self, from_address, to_address):
        self.set_from(from_address)
        self.set_to(to_address)

    def click_order_taxi_button(self):
        button = self.wait.until(EC.element_to_be_clickable(self.order_taxi_button))
        button.click()

    def select_comfort_tariff(self):
        self.scroll_into_view(self.comfort_tariff_card)
        card = self.wait.until(EC.element_to_be_clickable(self.comfort_tariff_card))
        card.click()

    def is_comfort_tariff_selected(self):
        card = self.wait.until(EC.visibility_of_element_located(self.comfort_tariff_card))
        return 'active' in (card.get_attribute('class') or '')

    def open_payment_modal(self):
        button = self.wait.until(EC.element_to_be_clickable(self.payment_method_button))
        button.click()

    def click_add_card_option(self):
        option = self.wait.until(EC.element_to_be_clickable(self.add_card_option))
        option.click()

    def set_card_number(self, card_number):
        field = self.wait.until(EC.visibility_of_element_located(self.card_number_field))
        field.clear()
        field.send_keys(card_number)

    def set_card_code(self, card_code):
        field = self.wait.until(EC.visibility_of_element_located(self.card_code_field))
        field.clear()
        field.send_keys(card_code)

    def submit_card_form(self):
        self.driver.find_element(*self.card_code_field).send_keys(Keys.TAB)
        button = self.wait.until(EC.element_to_be_clickable(self.add_card_submit_button))
        button.click()

    def add_credit_card(self, card_number, card_code):
        self.click_add_card_option()
        self.set_card_number(card_number)
        self.set_card_code(card_code)
        self.submit_card_form()

    def close_payment_modal(self):
        button = self.wait.until(EC.element_to_be_clickable(self.close_payment_modal_button))
        button.click()

    def get_payment_method_text(self):
        element = self.wait.until(EC.visibility_of_element_located(self.payment_method_label))
        return element.text

    def open_phone_modal(self):
        self.scroll_into_view(self.phone_button)
        button = self.wait.until(EC.element_to_be_clickable(self.phone_button))
        button.click()

    def set_phone_number(self, phone_number):
        field = self.wait.until(EC.visibility_of_element_located(self.phone_input))
        field.clear()
        field.send_keys(phone_number)

    def click_phone_next_button(self):
        button = self.wait.until(EC.element_to_be_clickable(self.phone_next_button))
        button.click()

    def set_sms_code(self, code):
        field = self.wait.until(EC.visibility_of_element_located(self.sms_code_input))
        field.clear()
        field.send_keys(code)

    def click_sms_confirm_button(self):
        button = self.wait.until(EC.element_to_be_clickable(self.sms_confirm_button))
        button.click()

    def fill_phone_number(self, phone_number):
        self.open_phone_modal()
        self.set_phone_number(phone_number)
        self.click_phone_next_button()
        code = retrieve_phone_code(self.driver)
        self.set_sms_code(code)
        self.click_sms_confirm_button()

    def get_phone_number_text(self):
        element = self.wait.until(EC.visibility_of_element_located(self.phone_value_label))
        return element.text

    def set_comment(self, message):
        field = self.wait.until(EC.visibility_of_element_located(self.comment_field))
        field.clear()
        field.send_keys(message)

    def get_comment(self):
        field = self.wait.until(EC.visibility_of_element_located(self.comment_field))
        return field.get_property('value')

    def click_blanket_and_tissues_switch(self):
        reqs = self.driver.find_elements(By.CSS_SELECTOR, ".reqs")
        if reqs and "open" not in (reqs[0].get_attribute("class") or ""):
            reqs[0].find_element(By.CSS_SELECTOR, ".reqs-header").click()

        switch = self.scroll_into_view(self.blanket_and_tissues_switch)
        self.driver.execute_script("arguments[0].click();", switch)

    def is_blanket_and_tissues_selected(self):
        checkbox = self.wait.until(EC.presence_of_element_located(self.blanket_and_tissues_checkbox))
        return checkbox.is_selected()

    def add_ice_creams(self, count=2):
        reqs = self.driver.find_elements(By.CSS_SELECTOR, ".reqs")
        if reqs and "open" not in (reqs[0].get_attribute("class") or ""):
            reqs[0].find_element(By.CSS_SELECTOR, ".reqs-header").click()

        plus_btn = self.scroll_into_view(self.ice_cream_plus_button)
        for _ in range(count):
            self.driver.execute_script("arguments[0].click();", plus_btn)
    def get_ice_cream_count(self):
        value_el = self.wait.until(EC.presence_of_element_located(self.ice_cream_counter_value))
        return int(value_el.text.strip())

    def click_smart_button(self):
        btn = self.scroll_into_view(self.smart_button)
        self.wait.until(EC.element_to_be_clickable(self.smart_button))
        self.driver.execute_script("arguments[0].click();", btn)

    def is_car_search_modal_displayed(self):
        modal = self.wait.until(EC.visibility_of_element_located(self.car_search_modal_title))
        return modal.is_displayed()
class TestUrbanRoutes:
    driver = None

    @classmethod
    def setup_class(cls):
        options = webdriver.ChromeOptions()
        options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
        cls.driver = webdriver.Chrome(options=options)

    def test_set_route(self):
        self.driver.get(data.urban_routes_url)
        routes_page = UrbanRoutesPage(self.driver)
        address_from = data.address_from
        address_to = data.address_to
        routes_page.set_route(address_from, address_to)
        assert routes_page.get_from() == address_from
        assert routes_page.get_to() == address_to

    def test_select_comfort_tariff(self):
        self.driver.get(data.urban_routes_url)
        routes_page = UrbanRoutesPage(self.driver)
        routes_page.set_route(data.address_from, data.address_to)
        routes_page.click_order_taxi_button()
        routes_page.select_comfort_tariff()
        assert routes_page.is_comfort_tariff_selected()

    def test_add_credit_card(self):
        self.driver.get(data.urban_routes_url)
        routes_page = UrbanRoutesPage(self.driver)
        routes_page.set_route(data.address_from, data.address_to)
        routes_page.click_order_taxi_button()
        routes_page.select_comfort_tariff()
        routes_page.open_payment_modal()
        routes_page.add_credit_card(data.card_number, data.card_code)
        routes_page.close_payment_modal()
        assert routes_page.get_payment_method_text() == 'Tarjeta'

    def test_fill_phone_number(self):
        self.driver.get(data.urban_routes_url)
        routes_page = UrbanRoutesPage(self.driver)
        routes_page.set_route(data.address_from, data.address_to)
        routes_page.click_order_taxi_button()
        routes_page.select_comfort_tariff()
        routes_page.fill_phone_number(data.phone_number)
        assert routes_page.get_phone_number_text() == data.phone_number

    def test_write_comment_for_driver(self):
        self.driver.get(data.urban_routes_url)
        routes_page = UrbanRoutesPage(self.driver)
        routes_page.set_route(data.address_from, data.address_to)
        routes_page.click_order_taxi_button()
        routes_page.select_comfort_tariff()
        message = 'Favor llamar al llegar al portón principal'
        routes_page.set_comment(message)
        assert routes_page.get_comment() == message

    def test_select_blanket_and_tissues(self):
            self.driver.get(data.urban_routes_url)
            routes_page = UrbanRoutesPage(self.driver)
            routes_page.set_route(data.address_from, data.address_to)
            routes_page.click_order_taxi_button()
            routes_page.select_comfort_tariff()
            routes_page.click_blanket_and_tissues_switch()
            assert routes_page.is_blanket_and_tissues_selected() is True

    def test_order_two_ice_creams(self):
        self.driver.get(data.urban_routes_url)
        routes_page = UrbanRoutesPage(self.driver)
        routes_page.set_route(data.address_from, data.address_to)
        routes_page.click_order_taxi_button()
        routes_page.select_comfort_tariff()
        routes_page.add_ice_creams(2)
        assert routes_page.get_ice_cream_count() == 2

    def test_search_taxi_modal(self):
        self.driver.get(data.urban_routes_url)
        routes_page = UrbanRoutesPage(self.driver)
        routes_page.set_route(data.address_from, data.address_to)
        routes_page.click_order_taxi_button()
        routes_page.select_comfort_tariff()
        routes_page.click_smart_button()
        assert routes_page.is_car_search_modal_displayed() is True
    @classmethod
    def teardown_class(cls):
        cls.driver.quit()