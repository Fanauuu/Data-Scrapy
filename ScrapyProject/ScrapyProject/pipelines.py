# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
from distutils.log import log

# useful for handling different item types with a single interface
from itemadapter import ItemAdapter

import json

class ScrapyprojectPipeline:
    def __init__(self):
        self.items_by_category = {}

    def process_item(self, item, spider):

        # category = item['category_name']
        #
        # product_data = {
        #     'title': item['title'],
        #     'price': item['price'],
        #     'code': item['code'],
        #     'brand': item['brand'],
        #     'image': item['image'],
        #     'count': item['count'],
        #
        # }
        #
        # if category not in self.nested_data:
        #     self.nested_data[category] = []
        #
        # self.nested_data[category].append(product_data)

        category = item.get('category_name', 'Unknown')

        # Initialize category if it doesn't exist
        if category not in self.items_by_category:
            self.items_by_category[category] = {}

        # Create the product data structure you want
        product_data = {
            "title": item.get('title', 'N/A'),
            "price": item.get('price', 'N/A'),
            "code": item.get('code', 'N/A'),
            "brand": item.get('brand', 'N/A'),
            "image": item.get('image', 'N/A'),
            "review": item.get('review', '0')
        }

        self.items_by_category[category] = product_data


        with open('test.json', 'w', encoding='utf-8') as f:
            json.dump(self.items_by_category, f, ensure_ascii=False, indent=4)
        return item

    def close_spider(self, spider):
        with open('output.json', 'w', encoding='utf-8') as f:
            json.dump(self.items_by_category, f, ensure_ascii=False, indent=4)