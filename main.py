"""Парсер свежих статей с Хабра по ключевым словам."""

from urllib.parse import urljoin

from bs4 import BeautifulSoup
import requests


BASE_URL = 'https://habr.com'
ARTICLES_URL = f'{BASE_URL}/ru/articles/'
KEYWORDS = ['дизайн', 'фото', 'web', 'python']
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    ),
}


def get_articles(url):
    """Получить HTML-страницу и вернуть список блоков со статьями."""
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup.find_all('article')


def find_matching_articles(articles, keywords):
    """Отобрать статьи, в превью которых есть ключевые слова."""
    result = []
    lower_keywords = [word.lower() for word in keywords]

    for article in articles:
        preview_text = article.get_text(' ', strip=True).lower()
        if not any(word in preview_text for word in lower_keywords):
            continue

        title_block = article.find('h2')
        link_tag = title_block.find('a') if title_block else None
        time_tag = article.find('time')

        if not link_tag or not link_tag.get('href'):
            continue

        date = (
            time_tag.get('title') or time_tag.get_text(strip=True)
            if time_tag else 'Без даты'
        )
        title = link_tag.get_text(strip=True)
        link = urljoin(BASE_URL, link_tag['href'])
        result.append((date, title, link))

    return result


def main():
    """Запустить парсинг и вывести подходящие статьи."""
    articles = get_articles(ARTICLES_URL)
    matched = find_matching_articles(articles, KEYWORDS)

    for date, title, link in matched:
        print(f'{date} – {title} – {link}')


if __name__ == '__main__':
    main()