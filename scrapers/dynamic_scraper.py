from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time

def scrape_remoteok_jobs():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)

    url = "https://remoteok.com/"
    driver.get(url)
    time.sleep(3)
    
    soup = BeautifulSoup(driver.page_source, "html.parser")
    driver.quit()
    
    jobs = []
    for job in soup.select("tr.job"):
        title = job.select_one(".company_and_position [itemprop='title']")
        company = job.select_one(".companyLink")
        link = job.get("data-href")
        if title and company and link:
            jobs.append({
                "source": "RemoteOK",
                "title": title.get_text(strip=True),
                "company": company.get_text(strip=True),
                "link": "https://remoteok.com" + link
            })
    
    df = pd.DataFrame(jobs)
    df.to_csv("data/raw/remoteok_jobs.csv", index=False)
    return df
