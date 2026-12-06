# Grab vs Gojek vs Maxim: What Indonesian Users Complain About

A product analytics project on public Google Play reviews of Indonesia's three main ride-hailing apps. It looks at what frustrates users across the market, how fair the star ratings really are, and what each app could improve.

**Live dashboard:** https://garzetta.github.io/ride-hailing-review-analysis/ (no login needed)

## Data

- Source: public Google Play reviews (language: Indonesian, country: Indonesia), the newest 6,000 per app, collected on 6 Dec 2026 with `google-play-scraper`.
- Period analysed: 12 Oct to 5 Dec 2026, the window covered by all three apps (Gojek 4,410, Grab 3,646, Maxim 5,975 reviews).
- Fields: rating, review text, date, app version, developer reply and reply date. Reviewer names were not collected.

## 1. Is the star rating fair?

Maxim has the highest average, even though Grab and Gojek handled 89% of ride-hailing trips in Indonesia in H1 2025 (ABI Research). A closer look shows why:

| | Gojek | Grab | Maxim |
|---|---|---|---|
| Reviews per day | 80.2 | 66.3 | 108.6 |
| Reviews of 1-2 words | 23.7% | 45.2% | 51.0% |
| Same text as another review | 14.8% | 35.4% | 43.1% |
| Average rating, all reviews | 2.83 | 3.99 | 4.31 |
| Average rating, 5+ words | 2.10 | 2.85 | 3.26 |
| Average rating, 10+ words | 1.81 | 2.23 | 2.48 |

Maxim gets the most reviews per day, and about half are one or two words ("baik", "mantap", "bagus"), which suggests in-app rating prompts. Longer reviews are much more negative for every app, a common app store bias. The rating by review length is a fairer comparison than the overall average.

## 2. Market overview

1. **Waiting for a driver is the top complaint for all three apps** (46.9% of Gojek's, 27.8% of Grab's and 23.7% of Maxim's 1-2 star reviews). After 16 Nov it rose by 5.6 per 100 reviews at Gojek and 4.0 at Grab, so the problem grew across the market, not at one company.
2. **Cheaper delivery options often lead to long waits.** "Hemat"/"Murah" options appear in 10.3% of Gojek's, 4.4% of Grab's and 3.3% of Maxim's negative reviews, usually with drivers ignoring or cancelling budget orders.
3. **The apps answer complaints in very different ways.** Gojek replies fast (median 0.7 h) and greets 86.5% of users by name. Grab replies to 96.8% of complaints but slower (10.7 h) with a fixed template. Maxim replies to only 7.5%.

## 3. App by app

"Stands out" compares an app's share of negative reviews on a topic with the average of the other two apps.

**Gojek**
- Share of 1-2 star reviews grew from 45.4% (week of 12 Oct) to 57.7% (week of 30 Nov).
- Stands out: food and delivery orders, mostly GoFood (30.8% vs 12.8%), the budget option (10.3% vs 3.8%) and promos (9.5% vs 3.7%).
- 56 of its 2,295 negative reviews mention Grab, often as the faster choice.
- Doing well: fastest and most personal replies.
- Could do: fix driver matching for GoFood and the budget option, for example by showing a realistic waiting time before ordering.

**Grab**
- Weekly average fell from 4.15 (week of 9 Nov) to 3.83 (week of 30 Nov), with more complaints about waiting (+4.0 per 100 reviews), price (+2.1) and customer service (+1.5).
- Stands out: driver cancellations (17.7% vs 13.6%), in-app ads (4.1% vs 1.2%) and account or login problems (7.2% vs 5.8%).
- Doing well: fewer waiting complaints than Gojek (6.5 vs 24.4 per 100 reviews) and a reply to almost every complaint.
- Could do: reduce cancellations after an order is accepted, limit ads during booking, make replies faster and issue-specific.

**Maxim**
- Share of 1-2 star reviews fell from 22.5% to 10.3%, but 51% of its reviews are one or two words, so this may reflect more rating prompts rather than better service.
- Stands out: payment, wallet and refund problems, often KasPro top-ups that do not arrive (19.7% vs 12.6%), maps and pickup location (14.2% vs 9.1%) and driver behaviour such as asking for extra money (10.7% vs 6.5%).
- Doing well: fewest waiting complaints (3.7 per 100 reviews).
- Could do: make wallet top-ups reliable, reply to complaints, set clearer fare rules for drivers.

## Method

1. `scrape_reviews.py` collects reviews with `google-play-scraper`.
2. `categories.py` holds keyword rules for 14 complaint topics written for informal Indonesian (for example "nunggu", "cancel", "ongkir", "titik"). A review can have more than one topic. The rules label 83 to 90% of negative reviews with five or more words.
3. `analyze.py` cleans the data, keeps the common date window, and writes the summary tables in `outputs/` (summary, rating distribution, weekly trend, complaint topics, change after 16 Nov per app, what stands out per app, review quality).

## Limitations

- Keyword rules miss sarcasm, typos and context. A fine-tuned IndoBERT classifier would be a natural next step.
- Play Store reviewers are not a random sample of all users, and unhappy users are more likely to write.
- Reply time is measured from the review's last edit, so reviews edited after a reply were excluded from that metric.
- The last week (30 Nov to 5 Dec) has six days only.
- Star averages mix quick prompted ratings with detailed reviews, so they should be read together with the review-length breakdown above.

## Run it yourself

```bash
pip3 install -r requirements.txt
python3 scrape_reviews.py   # about 3 minutes
python3 analyze.py
```

## Files

```
scrape_reviews.py      data collection
categories.py          complaint topic rules
analyze.py             cleaning, metrics and output tables
data/reviews_raw.csv   raw reviews
outputs/               summary tables and labeled reviews
docs/index.html        standalone interactive dashboard (served by GitHub Pages)
```
