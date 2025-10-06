import requests
from bs4 import BeautifulSoup
import pandas as pd

def scrape_techcrunch_articles(pages=2):
    articles = []
    base_url = "https://techcrunch.com/page/"
    
    for page in range(1, pages + 1):
        print(f"Scraping page {page}...")
        url = f"{base_url}{page}/"
        res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(res.text, "html.parser")
        
        for article in soup.select("a.post-block__title__link"):
            title = article.get_text(strip=True)
            link = article["href"]
            articles.append({"source": "TechCrunch", "title": title, "link": link})
    
    df = pd.DataFrame(articles)
    df.to_csv("data/raw/techcrunch_articles.csv", index=False)
    return df
