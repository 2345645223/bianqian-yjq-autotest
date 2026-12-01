#类 = 属性+方法
from selenium.webdriver.common.by import By

from common.basepage import basePage


class LoginPage(basePage):
     url = 'http://localhost:8080/user/login'
     username = By.NAME, "username"
     password = By.NAME, "password"
     code = By.NAME, "code"
     btn = By.CLASS_NAME, "btn"
     def loginpage(self, username, password,code):
          self.Url(self.url)
          self.input_text(self.username, username)
          self.input_text(self.password, password)
          self.input_text(self.code, code)
          self.click(self.btn)




