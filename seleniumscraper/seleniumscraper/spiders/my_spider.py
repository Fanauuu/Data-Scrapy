import logging
import time

import scrapy
from scrapy_selenium import SeleniumRequest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

from seleniumscraper.items import SeleniumscraperItem


class MySpiderSpider(scrapy.Spider):
    name = "my_spider"

    def start_requests(self):
        logging.info("Starting to request link")
        yield SeleniumRequest(
            url="""https://web-scraping.dev/login?cookies=""",
            callback=self.cookie_click,
            wait_time=10,
            wait_until=EC.presence_of_element_located((By.ID, 'cookie-ok'))
        )

    def cookie_click(self, response):
        driver = response.meta["driver"]

        # Click cookie button  using .click()
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "cookie-ok"))
        ).click()
        logging.info("Cookie button clicked")
        time.sleep(1)

        # Go to login page by passing url
        driver.get("https://web-scraping.dev/login?cookies=")

        # Xpath for fill login form
        xpath_username = '/html/body/div[1]/div[1]/form/div[1]/input'
        xpath_password = '/html/body/div[1]/div[1]/form/div[2]/input'

        # Input using .sendkeys()
        # username
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, xpath_username))
        ).send_keys('user123')

        # password
        driver.find_element(By.XPATH, xpath_password).send_keys('password')

        # using .click() to submit
        WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '/html/body/div[1]/div[1]/form/button'))
        ).click()
        logging.info("Login submitted")
        time.sleep(2)

        # Navigate to testimonials using .click()
        driver.find_element(By.XPATH, '//*[@id="navbarContent"]/ul[1]/li[4]/a').click()
        time.sleep(2)

        yield SeleniumRequest(
            url="""https://web-scraping.dev/testimonials""",
            callback=self.parse,
            wait_time=10,
            dont_filter=True,
            script="""
            let lastHeight =  document.body.scrollHeight
            while (true) {
                window.scrollTo(0, document.body.scrollHeight)
                await new Promise(resolve => setTimeout(resolve, 2000));
            
                let newHeight =  document.body.scrollHeight
                if (newHeight === lastHeight) {
                    break;
                }
                lastHeight = newHeight;
            }
            """
        )

    def parse(self, response):

        # select all testimonial divs
        testimonials = response.css('div.testimonial')

        for testimonial in testimonials:
            item = SeleniumscraperItem()
            text = testimonial.xpath('.//p[@class="text"]/text()').get()
            stars = testimonial.xpath('.//span[@class="rating"]/svg')
            rate = len(stars)
            item['text'] = text
            item['rate'] = rate
            print(f'text: {text}, rate: {rate}')
            yield item
