# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ScrapyprojectItem(scrapy.Item):
    # define the fields for your item here like:
    category_name = scrapy.Field()
    title = scrapy.Field()
    price = scrapy.Field()
    code = scrapy.Field()
    brand = scrapy.Field()
    image = scrapy.Field()
    review = scrapy.Field()
    pass
