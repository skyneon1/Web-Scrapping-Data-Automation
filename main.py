import os
import pandas as pd
import matplotlib.pyplot as plt
from scrapers import scrape_techcrunch_articles, scrape_remoteok_jobs

DATA_DIRS = [
    os.path.join("data", "raw"),
    os.path.join("data", "cleaned"),
]

def ensure_data_dirs():
    for d in DATA_DIRS:
        os.makedirs(d, exist_ok=True)

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "title" in df.columns:
        df["title"] = df["title"].astype(str).str.strip()
    if "link" in df.columns:
        df.drop_duplicates(subset="link", inplace=True)
    return df

def run():
    ensure_data_dirs()
    print("Starting data extraction...")
    df1 = scrape_techcrunch_articles(pages=2)
    df2 = scrape_remoteok_jobs()

    print("Cleaning and merging data...")
    combined = pd.concat([df1, df2], ignore_index=True)
    cleaned = clean_data(combined)
    cleaned.to_csv("data/cleaned/cleaned_data.csv", index=False)
    print(f"Saved cleaned dataset with {len(cleaned)} rows.")

def plot_source_distribution():
    ensure_data_dirs()
    path = os.path.join("data", "cleaned", "cleaned_data.csv")
    if not os.path.exists(path):
        print("No cleaned dataset found. Run() first.")
        return
    df = pd.read_csv(path)
    ax = df["source"].value_counts().plot(kind="bar", color="skyblue")
    ax.set_title("Articles / Jobs by Source")
    ax.set_xlabel("Source")
    ax.set_ylabel("Count")
    plt.tight_layout()
    plt.savefig("data/cleaned/source_distribution.png")
    print("Saved plot to data/cleaned/source_distribution.png")

if __name__ == "__main__":
    run()
