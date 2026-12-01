class basePage:
    #实例化对象
    def __init__(self, driver):
         self.driver = driver
        #元素定位方法
    def locator(self, locator):
        self.driver.find_element(*locator)
    #输入
    def input_text(self, locator, text):
        self.driver.find_element(*locator).send_keys(text)
    #点击
    def click(self, locator):
        self.driver.find_element(*locator).click()
    def Url(self,url):
        self.driver.get(url)