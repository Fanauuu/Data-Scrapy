import logging
from os.path import split

import scrapy
from pyasn1.codec.streaming import peekIntoStream
from scrapy.utils.python import unique
from unicodedata import category

from ScrapyProject.items import ScrapyprojectItem


class GoldoneComputerSpider(scrapy.Spider):
    name = "goldone_computer"
    allowed_domains = ["www.goldonecomputer.com"]
    start_urls = ["https://www.goldonecomputer.com/"]

    def parse(self, response):
        main_category_links = response.css('ul#nav-one > li.top_level > a::attr(href)').getall()

        for link in main_category_links:
            # Extract category name from the link text before following it
            category_text = response.css('ul#nav-one > li.top_level > a::text').getall()
            # Get the category name that corresponds to this link
            category_index = main_category_links.index(link)
            if category_index < len(category_text):
                category_name = category_text[category_index].strip()
            else:
                category_name = 'Unknown'

            yield response.follow(
                link,
                callback=self.parse_category,
                meta={'category_name': category_name}  # Pass category name in meta to get it back by response.meta
            )

    def parse_category(self, response):
        category_name = response.meta.get('category_name', 'N/A')
        self.logger.info("Parsing category {}".format(category_name))
        for cate in category_name:
            print(f'this is the category name: {cate}')

        product_link = response.xpath('//div[@class="caption"]/h4/a/@href').getall()
        for link in product_link:
            yield response.follow(link, callback=self.parse_product, meta={'category_name': category_name})
        # Handle pagination
        pagination_links = response.xpath('//div[@class="pagination-wrapper"]//ul[@class="pagination"]/li/a/@href').getall()

        if pagination_links:
            for page_link in pagination_links:
                absolute_url = response.urljoin(page_link.strip())
                print(f'page : {absolute_url}')
                yield scrapy.Request(absolute_url, callback=self.parse_category, meta={'category_name': category_name})
        else:
            print(f'no next page')

    def parse_product(self, response):
        item = ScrapyprojectItem()
        item['category_name'] = response.meta.get('category_name', 'N/A')
        title = response.css('div.product-right h3.product-title::text').get()
        item['title'] = title if title else 'N/A'

        price_selectors = [
            '//h3[@class="special-price"]/text()',
            '//ul[contains(@class, "price")]/li/h3/text()',
            '//span[@class="price-new"]/text()',
            '//span[@class="price-old"]/text()',
            '//div[@class="price"]//text()[contains(., "$")]',
        ]

        price = None
        for selector in price_selectors:
            price_elements = response.xpath(selector).getall()
            for price_text in price_elements:
                if price_text and '$' in price_text:
                    item['price'] = price_text.strip()
                    self.logger.info(f"Extracted price: {item['price']} using selector: {selector}")
                    price = price_text
                    break
            if price:
                break

        if not price:
            item['price'] = 'N/A'
            self.logger.warning(f"No price found on {response.url}")

        # codes = response.xpath('//span[@class="desc"]/following-sibling::text()').get()
        code_selectors = [
            '//span[@class="desc"]/following-sibling::text()',
            '//div[contains(@class, "product-code")]//text()',
            '//span[contains(text(), "Product Code")]/following-sibling::text()',
            '//span[contains(text(), "Model")]/following-sibling::text()',
        ]
        code = None
        for selector in code_selectors:
            code = response.xpath(selector).get()
            if code and code.strip():
                item['code'] = code.strip()
                break

        if not code:
            item['code'] = 'N/A'

        # brands = response.xpath('//*[@id="content"]/div[1]/div[2]/ul[1]/li[1]/a/text()').get()
        brand_selectors = [
            '//*[@id="content"]/div[1]/div[2]/ul[1]/li[1]/a/text()',
            '//span[contains(@class, "brand")]//text()',
        ]
        brand = None
        for selector in brand_selectors:
            brand = response.xpath(selector).get()
            if brand and brand.strip():
                item['brand'] = brand.strip()
                break

        if not brand:
            item['brand'] = 'N/A'

        image = response.xpath('//div[@class="image"]/a/img/@src').get()
        item['image'] = response.urljoin(image) if image else 'N/A'

        reviews = response.xpath('//a[@class="review-count"]/text()').getall()
        for review in reviews:
            if review.strip():
                item['review'] = review.strip()
            else:
                item['review'] = 'N/A'

        yield item

