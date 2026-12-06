"""
Grab vs Gojek vs Maxim: Play Store review analysis.
Input : data/reviews_raw.csv (from scrape_reviews.py)
Output: outputs/*.csv
"""
import os
import pandas as pd
from categories import categorize, CATEGORIES

START, END = "2026-10-12", "2026-12-05"   # common window covered by all three apps
APPS = ["Grab", "Gojek", "Maxim"]
os.makedirs("outputs", exist_ok=True)

# ---------- 1. Clean ----------
d = pd.read_csv("data/reviews_raw.csv")
d = d.drop_duplicates("reviewId")
d["content"] = d["content"].fillna("").str.strip()
d["at"] = pd.to_datetime(d["at"])
d["repliedAt"] = pd.to_datetime(d["repliedAt"])
d = d[(d["at"] >= START) & (d["at"] < pd.Timestamp(END) + pd.Timedelta(days=1))].copy()
d["negative"] = d["score"] <= 2
d["n_words"] = d["content"].str.split().str.len()
d["replied"] = d["replyContent"].notna() & (d["replyContent"].fillna("") != "")
d["reply_hours"] = (d["repliedAt"] - d["at"]).dt.total_seconds() / 3600
d.loc[d["reply_hours"] < 0, "reply_hours"] = None   # review edited after reply -> unreliable
d["categories"] = d["content"].apply(categorize)
d["week"] = d["at"].dt.to_period("W-SUN").dt.start_time.dt.date

# ---------- 2. Summary per app ----------
rep = d[d["replied"]].copy()
# a reply is "personalized" when it greets the reviewer by name, e.g. "Kak Rina"
rep["personalized"] = rep["replyContent"].str.contains(r"Kak [A-Z][a-z]+")

rows = []
for a in APPS:
    x = d[d.app == a]; neg = x[x.negative]; r = rep[rep.app == a]
    rows.append({
        "app": a,
        "reviews": len(x),
        "avg_rating": round(x.score.mean(), 2),
        "pct_negative": round(100 * x.negative.mean(), 1),
        "pct_5_star": round(100 * (x.score == 5).mean(), 1),
        "reply_rate_negative": round(100 * neg.replied.mean(), 1),
        "reply_rate_positive": round(100 * x[x.score >= 4].replied.mean(), 1),
        "median_reply_hours_negative": round(neg.reply_hours.median(), 1),
        "pct_replied_within_24h_negative": round(100 * (neg.reply_hours <= 24).sum() / max(neg.replied.sum(), 1), 1),
        "pct_replies_personalized": round(100 * r.personalized.mean(), 1) if len(r) else None,
        "median_words_negative": int(neg.n_words.median()),
    })
summary = pd.DataFrame(rows)
summary.to_csv("outputs/summary_by_app.csv", index=False)

# ---------- 3. Rating distribution ----------
dist = (d.groupby("app").score.value_counts(normalize=True).mul(100).round(1)
          .rename("pct").reset_index().sort_values(["app", "score"]))
dist.to_csv("outputs/rating_distribution.csv", index=False)

# ---------- 4. Weekly trend ----------
weekly = (d.groupby(["app", "week"])
            .agg(reviews=("score", "size"), avg_rating=("score", "mean"), pct_negative=("negative", "mean"))
            .reset_index())
weekly["avg_rating"] = weekly.avg_rating.round(2)
weekly["pct_negative"] = (100 * weekly.pct_negative).round(1)
weekly.to_csv("outputs/weekly_trend.csv", index=False)

# ---------- 5. Complaint categories (negative reviews, multi-label) ----------
neg = d[d.negative].explode("categories").dropna(subset=["categories"])
cat = neg.groupby(["app", "categories"]).size().rename("mentions").reset_index()
neg_tot = d[d.negative].groupby("app").size()
all_tot = d.groupby("app").size()
cat["pct_of_negative_reviews"] = (100 * cat.mentions / cat.app.map(neg_tot)).round(1)
cat["per_100_reviews"] = (100 * cat.mentions / cat.app.map(all_tot)).round(1)
cat = cat.rename(columns={"categories": "category"}).sort_values(["app", "mentions"], ascending=[True, False])
cat.to_csv("outputs/complaint_categories.csv", index=False)

coverage = d[d.negative & (d.n_words >= 5)].groupby("app")["categories"].apply(lambda s: round(100 * (s.str.len() > 0).mean(), 1))
coverage.rename("pct_negative_5plus_words_categorized").to_csv("outputs/category_coverage.csv")

# ---------- 6. What changed in late November, per app ----------
SPLIT = "2026-11-16"
rows = []
for a in APPS:
    x = d[d.app == a]
    before, after = x[x["at"] < SPLIT], x[x["at"] >= SPLIT]
    for c in CATEGORIES:
        b = round(100 * before["categories"].apply(lambda cs: c in cs).mean(), 1)
        f = round(100 * after["categories"].apply(lambda cs: c in cs).mean(), 1)
        rows.append({"app": a, "category": c, "before": b, "after": f, "change": round(f - b, 1)})
pd.DataFrame(rows).to_csv("outputs/period_change.csv", index=False)

# what stands out for each app: share of its negative reviews vs the average of the other two
piv = cat.pivot(index="category", columns="app", values="pct_of_negative_reviews").fillna(0)
dist_rows = []
for a in APPS:
    others = [o for o in APPS if o != a]
    for c in piv.index:
        rv = round(piv.loc[c, others].mean(), 1)
        dist_rows.append({"app": a, "category": c, "pct_of_negative_reviews": piv.loc[c, a],
                          "rivals_avg": rv, "difference": round(piv.loc[c, a] - rv, 1)})
pd.DataFrame(dist_rows).to_csv("outputs/stands_out.csv", index=False)

# ---------- 7. Competitor mentions in negative reviews ----------
pats = {"Gojek": "grab", "Grab": "gojek|gocar|gofood|maxim", "Maxim": "grab|gojek|gocar|gofood"}
comp = []
for a, pat in pats.items():
    x = d[(d.app == a) & d.negative]
    hits = x["content"].str.lower().str.contains(pat)
    comp.append({"app": a, "negative_reviews": len(x), "mention_competitor": int(hits.sum()),
                 "pct": round(100 * hits.mean(), 1)})
pd.DataFrame(comp).to_csv("outputs/competitor_mentions.csv", index=False)

# ---------- 8. Is the star rating fair? Review quality per app ----------
n_days = (pd.Timestamp(END) - pd.Timestamp(START)).days + 1
norm = d["content"].str.lower().str.strip()
d["dup_text"] = norm.groupby([d["app"], norm]).transform("size") > 1
q = []
for a in APPS:
    x = d[d.app == a]
    q.append({
        "app": a,
        "reviews_per_day": round(len(x) / n_days, 1),
        "pct_two_words_or_less": round(100 * (x.n_words <= 2).mean(), 1),
        "pct_duplicate_text": round(100 * x.dup_text.mean(), 1),
        "avg_rating_all": round(x.score.mean(), 2),
        "avg_rating_5plus_words": round(x[x.n_words >= 5].score.mean(), 2),
        "avg_rating_10plus_words": round(x[x.n_words >= 10].score.mean(), 2),
        "reviews_5plus_words": int((x.n_words >= 5).sum()),
        "reviews_10plus_words": int((x.n_words >= 10).sum()),
    })
pd.DataFrame(q).to_csv("outputs/review_quality.csv", index=False)

# ---------- 9. Save labeled data ----------
out = d.drop(columns=["reviewId", "dup_text"]).copy()
out["categories"] = out["categories"].str.join("; ")
out.to_csv("outputs/reviews_labeled.csv", index=False)

print(summary.to_string(index=False))
print("\nCoverage:\n", coverage.to_string())
print("\nTop categories (Grab):\n", cat[cat.app == "Grab"].to_string(index=False))
