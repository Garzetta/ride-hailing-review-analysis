"""
Scrape Indonesian Play Store reviews for Grab, Gojek, and Maxim.
Run:  pip3 install google-play-scraper
      python3 scrape_reviews.py
Output: data/reviews_raw.csv
"""
import csv, os, time
from google_play_scraper import reviews, Sort

APPS = {
    "Grab": "com.grabtaxi.passenger",
    "Gojek": "com.gojek.app",
    "Maxim": "com.taxsee.taxsee",
}
TARGET_PER_APP = 6000   # newest reviews per app
BATCH = 200

FIELDS = ["app", "reviewId", "at", "score", "content", "thumbsUpCount",
          "reviewCreatedVersion", "replyContent", "repliedAt"]

os.makedirs("data", exist_ok=True)
out_path = os.path.join("data", "reviews_raw.csv")

with open(out_path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    for app, pkg in APPS.items():
        got, token = 0, None
        print(f"Scraping {app} ...")
        while got < TARGET_PER_APP:
            try:
                res, token = reviews(pkg, lang="id", country="id", sort=Sort.NEWEST,
                                     count=BATCH, continuation_token=token)
            except Exception as e:
                print("  retrying after error:", e)
                time.sleep(3)
                continue
            if not res:
                break
            for r in res:
                w.writerow({
                    "app": app,
                    "reviewId": r.get("reviewId"),
                    "at": r.get("at"),
                    "score": r.get("score"),
                    "content": (r.get("content") or "").replace("\n", " "),
                    "thumbsUpCount": r.get("thumbsUpCount"),
                    "reviewCreatedVersion": r.get("reviewCreatedVersion"),
                    "replyContent": (r.get("replyContent") or "").replace("\n", " "),
                    "repliedAt": r.get("repliedAt"),
                })
            got += len(res)
            print(f"  {app}: {got} reviews")
            if token is None:
                break
            time.sleep(0.5)

print("Done! Saved to", out_path)
