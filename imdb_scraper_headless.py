from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time
import os

def scrape_imdb_top_250():
    url = "https://www.imdb.com/chart/top/"

    # ✅ Chrome Options
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    # ✅ Setup ChromeDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    print("⏳ Loading IMDb Top 250 Movies page...")
    driver.get(url)
    time.sleep(5)

    html = driver.page_source
    driver.quit()

    soup = BeautifulSoup(html, "html.parser")

    movies = []
    movie_items = soup.select("li.ipc-metadata-list-summary-item")

    for item in movie_items:
        title_tag = item.select_one("h3.ipc-title__text")
        rating_tag = item.select_one("span.ipc-rating-star--rating")

        # ✅ Updated selector for release year (works with new IMDb layout)
        year_tag = item.select_one("div.cli-title-metadata span:nth-of-type(1)")

        if title_tag and rating_tag:
            full_title = title_tag.text.strip()
            parts = full_title.split(". ", 1)
            rank = parts[0] if len(parts) > 1 else ""
            title = parts[1] if len(parts) > 1 else full_title
            rating = rating_tag.text.strip()
            year = year_tag.text.strip() if year_tag else "N/A"

            movies.append({
                "Rank": rank,
                "Movie Name": title,
                "Released Year": year,
                "IMDb Rating": rating
            })

    df = pd.DataFrame(movies)

    # ✅ Save safely to your folder
    output_file = os.path.join(os.getcwd(), "imdb_top250_movies.csv")
    df.to_csv(output_file, index=False, encoding="utf-8")

    print(f"✅ Saved {len(df)} movies to {output_file}")
    if len(df) < 250:
        print("⚠ Warning: Less than 250 movies fetched. IMDb layout may have changed.")
    else:
        print("🎉 Successfully fetched all 250 movies including release years!")

# ✅ Correct main guard
if __name__ == "__main__":
    scrape_imdb_top_250()
