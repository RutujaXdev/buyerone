# BuyerOne

I built this project to explore a real-world Customer Data Platform (CDP) problem in the real estate industry.

**The problem:** One person might browse property prices on a website, fill out an advertisement form, and later visit a sales office. In the company's database, these interactions could appear as records belonging to three different people.

I used synthetic customer data with deliberately messy names and phone numbers to simulate this problem.

![Buyer lead dashboard](dashboard_page1.png)

![Data quality and matching accuracy](dashboard_page2.png)

## What it does

The project cleans customer data, matches records using phone numbers and email addresses, and consolidates them into buyer profiles.

It also classifies buyers as Hot, Warm or Cold based on their buying intent and evaluates the accuracy of the record-matching process.

## What I found

- 2,203 records were consolidated into 664 buyer profiles, against 500 simulated buyers.
- 97.2% precision: most predicted matches were correct.
- 75.2% recall: the system found 75.2% of the true matches among identifiable records.

The matching process isn't perfect. Family members sharing a phone number can get merged into one profile, while missing email addresses or incorrect phone digits can cause records belonging to the same person to remain separate.

## Run it

```
python run_all.py
```

## What I want to try next

Implementing fuzzy name matching to identify more missed matches.
