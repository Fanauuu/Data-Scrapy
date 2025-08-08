import re

from bs4 import BeautifulSoup
import requests
import json

url = 'https://www.womansday.com/relationships/dating-marriage/a41055149/best-pickup-lines/'

response = requests.get(url)

soup = BeautifulSoup(response.text, 'html.parser')
print(response)

titles = soup.select('section > h2')
dic_titles = {}

for title in titles:
    content_list = []
    content_section = title.find_next('ul')
    if content_section:
        for item in content_section.find_all('li'):
            text = item.text.strip()
            clean_text = re.sub(r'\s*RELATED:.*$', '', text, flags=re.IGNORECASE).strip()
            if clean_text and clean_text not in content_list:
                content_list.append(clean_text)

    dic_titles[title.text.strip()] = content_list

output = json.dumps(dic_titles, ensure_ascii=False, indent=10)
with open('pickup.json', 'w', encoding='utf-8') as f:
    f.write(output)
print(output)
