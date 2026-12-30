import os
import sys
import threading
import traceback
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from datetime import datetime, timedelta, timezone
from PyQt5.QtWidgets import *
from selenium import webdriver
from PyQt5.uic import loadUiType
from selenium.webdriver.common.by import By
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import sender


login, _ = loadUiType('front/login_page.ui')
ui, _ = loadUiType('front/main_page.ui')

TEHRAN = timezone(timedelta(hours=3, minutes=30))  # Iran has no daylight saving time


class Stopped(Exception):
    """The user pressed Stop."""


class OrderError(Exception):
    """The order cannot be prepared as requested."""


def normalize(name):
    # Treat Arabic and Persian forms of the same letters as equal
    name = name.replace('\u064a', '\u06cc').replace('\u0643', '\u06a9').replace('\u200c', ' ')
    return ' '.join(name.split())


def parse_number(text):
    # int() also understands Persian digits
    text = text.replace(',', '').replace('\u066c', '').strip()
    return int(text) if text.isdecimal() else 0


class Login(QMainWindow, login):

    def __init__(self):
        QMainWindow.__init__(self)
        self.setupUi(self)

        self.setWindowTitle("Login page")
        self.setWindowIcon(QIcon('python.png'))

        self.Handel_Buttons()

    def handel_login(self):

        try:
            username = self.username.text()
            password = self.password.text()
        except:
            print(self.username)

        if username !='' and password !='':
            self.login(username, password)
        else:
            self.meesage_error((183, 4, 4), "Your Username or password must be not empty !")

    def Handel_Buttons(self):

        self.LoginpageButton.clicked.connect(self.handel_login)

    def login(self, username, password):
        self.window = MainApp(username, password)
        self.window.setFixedSize(self.window.size())
        self.window.show()
        self.hide()

    def meesage_error(self, color, message):

        palette = self.statusBar().palette()
        palette.setColor(self.statusBar().foregroundRole(),
                         QColor(*color))
        self.statusBar().setPalette(palette)
        self.statusBar().showMessage(message)


class Trader(QThread):
    """Logs in, prepares the order and sends it, without blocking the window."""

    message = pyqtSignal(str)

    def __init__(self, username, password, stock_name, quantity, price, start_at, max_accepted):
        QThread.__init__(self)
        self.username = username
        self.password = password
        self.stock_name = normalize(stock_name)
        self.quantity = quantity
        self.price = price
        self.start_at = start_at
        self.max_accepted = max_accepted
        self.stop_event = threading.Event()
        self.driver = None

    def say(self, text):
        print(text, flush=True)
        self.message.emit(text)

    def stop(self):
        self.stop_event.set()

    def run(self):
        try:
            self.driver = self.open_browser()
            self.log_in(self.driver)
            self.open_stock(self.driver)
            self.prepare_order(self.driver)
            self.send_orders(self.driver)
        except Stopped:
            self.say('Stopped by user')
        except OrderError as error:
            self.say(f'Not sent: {error}')
        except Exception as error:
            # Closing Chrome can also surface as a plain connection error
            self.report(error)

    def report(self, error):
        # Chrome stays open so the page that failed can be inspected
        reason = getattr(error, 'msg', None) or type(error).__name__
        try:
            page = self.driver.current_url.split('?')[0].split('#')[0]
            sender.stop(self.driver)
        except Exception:
            self.say('Stopped: Chrome was closed or could not start')
            print(reason)
            return
        self.say(f'Stopped: page step failed, see the terminal ({reason})')
        traceback.print_tb(error.__traceback__, limit=3)
        print('Page:', page)

    def wait_for(self, driver, timeout, condition, message=''):
        def check(d):
            if self.stop_event.is_set():
                raise Stopped
            return condition(d)
        return WebDriverWait(driver, timeout, poll_frequency=0.2,
                             ignored_exceptions=(StaleElementReferenceException,)).until(check, message)

    def clickable(self, driver, timeout, css):
        return self.wait_for(driver, timeout, EC.element_to_be_clickable((By.CSS_SELECTOR, css)), f'Not found: {css}')

    def open_browser(self):
        self.say('Opening Chrome ...')
        # Ignore any (possibly outdated) chromedriver on PATH; Selenium downloads a matching one
        os.environ.setdefault('SE_SKIP_DRIVER_IN_PATH', 'true')
        options = webdriver.ChromeOptions()
        # Keep timers exact when the Chrome window is covered or in the background
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-backgrounding-occluded-windows')
        options.add_argument('--disable-renderer-backgrounding')
        return webdriver.Chrome(options=options)

    def log_in(self, driver):
        self.say('Logging in ...')
        # EasyTrader redirects to the Mofid login page, and back again after login
        driver.get('https://d.easytrader.ir/')
        self.clickable(driver, 30, '[name="Username"]').send_keys(self.username)
        password_field = driver.find_element(By.NAME, 'Password')
        password_field.send_keys(self.password)
        if self.stop_event.wait(1):
            raise Stopped
        password_field.send_keys(Keys.RETURN)

    def open_stock(self, driver):
        # Long wait: leaves time to enter a captcha or SMS code by hand
        search_icon = self.clickable(driver, 120, '[data-cy="search-menu-icon"]')
        self.say(f'Opening {self.stock_name} ...')
        # The icon toggles the panel, so only click it when the panel is closed
        if not driver.find_elements(By.CSS_SELECTOR, 'input[data-cy="layout-search-input"]'):
            search_icon.click()
        stock_field = self.clickable(driver, 15, 'input[data-cy="layout-search-input"]')
        stock_field.clear()
        stock_field.send_keys(self.stock_name)

        # Click only the result whose name matches exactly, never just the first one
        prefix = 'search-item-name-'

        def exact_result(d):
            for item in d.find_elements(By.CSS_SELECTOR, f'[data-cy^="{prefix}"]'):
                if normalize(item.get_attribute('data-cy')[len(prefix):]) == self.stock_name:
                    return item
            return False

        self.wait_for(driver, 15, exact_result, f'No exact search result for "{self.stock_name}"').click()
        self.wait_for(driver, 15, lambda d: normalize(d.find_element(
            By.CSS_SELECTOR, '[data-cy="symbol-header-symbol-name"]').text) == self.stock_name,
            f'Page did not switch to "{self.stock_name}"')

    def fill(self, driver, css, value):
        field = self.clickable(driver, 15, css)
        field.click()
        field.send_keys(Keys.COMMAND if sys.platform == 'darwin' else Keys.CONTROL, 'a')
        field.send_keys(str(value))
        self.wait_for(driver, 5, lambda d: parse_number(field.get_property('value')) == value,
                  f'Could not enter {value}')

    def prepare_order(self, driver):
        # Opens and fills the form; nothing is sent here
        self.clickable(driver, 15, '[data-cy="order-buy-btn"]').click()
        self.fill(driver, '[data-cy="order-form-input-quantity"]', self.quantity)
        self.fill(driver, '[data-cy="order-form-input-price"]', self.price)
        limits = [parse_number(driver.find_element(By.CSS_SELECTOR, f'[data-cy="order-form-{side}-price"]').text)
                  for side in ('min', 'max')]
        if all(limits) and not limits[0] <= self.price <= limits[1]:
            raise OrderError(f'price must be between {limits[0]:,} and {limits[1]:,}')
        self.clickable(driver, 10, '[data-cy="oms-order-form-submit-button-buy"]')

    def send_orders(self, driver):
        sender.start(driver, self.stock_name, self.quantity, self.price,
                     int(self.start_at.timestamp() * 1000), self.max_accepted)
        self.say(f'Ready: {self.quantity:,} x {self.stock_name} at {self.price:,}, '
                 f'starts {self.start_at:%H:%M:%S} Tehran')
        last = None
        while True:
            if self.stop_event.is_set():
                sender.stop(driver)
            state = sender.status(driver)
            if state is None:
                raise OrderError('the page was reloaded, sending has stopped')
            counts = (f"clicks {state['clicks']}, rejected {state['rejected']}, "
                      f"accepted {state['accepted']}, filled {state['filled']}")
            if not state['running']:
                reasons = {'user': 'Stopped by user', 'filled': 'Order filled',
                           'accepted': 'Order accepted, waiting in the market',
                           'form-changed': 'Stopped: the order form changed',
                           'app-lost': 'Stopped: lost contact with the page'}
                self.say(f"{reasons.get(state['reason'], state['reason'])} ({counts})")
                return
            if state['started'] and counts != last:
                self.say('Sending: ' + counts)
                last = counts
            self.stop_event.wait(0.3)


class MainApp(QMainWindow, ui):

    def __init__(self, username, password):
        self.username = username 
        self.password = password
        self.trader = None

        QMainWindow.__init__(self)
        self.setupUi(self)
        self.setWindowTitle("App")
        self.setWindowIcon(QIcon('python.png'))
        self.StopButton.setEnabled(False)
        self.Handel_Buttons()

    def Handel_Buttons(self):

        self.StartButton.clicked.connect(self.start)
        self.StopButton.clicked.connect(self.stop)

    def start(self):

        stock_name = self.stock_name.text().strip()
        quantity = parse_number(self.stock_num.text())
        price = parse_number(self.stock_price.text())
        if not stock_name or not quantity or not price:
            self.statusBar().showMessage('Enter the stock name, quantity and price')
            return

        now = datetime.now(TEHRAN)
        chosen = self.timeEdit.time()
        start_at = now.replace(hour=chosen.hour(), minute=chosen.minute(), second=chosen.second(), microsecond=0)
        if start_at <= now and not self.confirm_now(start_at, now):
            return

        if self.trader and self.trader.driver:
            try:
                self.trader.driver.quit()
            except Exception:
                pass  # already closed
        self.trader = Trader(self.username, self.password, stock_name, quantity, price,
                             start_at, self.max_accepted.value())
        self.trader.message.connect(self.statusBar().showMessage)
        self.trader.finished.connect(self.trader_finished)
        self.StartButton.setEnabled(False)
        self.StopButton.setEnabled(True)
        self.trader.start()

    def confirm_now(self, start_at, now):
        answer = QMessageBox.question(
            self, 'Start now?',
            f'{start_at:%H:%M:%S} has already passed in Tehran (now {now:%H:%M:%S}).\n'
            'Send orders as soon as the form is ready?')
        return answer == QMessageBox.Yes

    def stop(self):

        self.StopButton.setEnabled(False)
        self.statusBar().showMessage('Stopping ...')
        self.trader.stop()

    def trader_finished(self):

        self.StartButton.setEnabled(True)
        self.StopButton.setEnabled(False)

    def closeEvent(self, event):

        if self.trader and self.trader.isRunning():
            self.trader.stop()
            # The page also stops by itself if this app disappears
            self.trader.wait(10000)
        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = Login()
    window.setFixedSize(600, 300)
    window.show()
    app.exec_()
