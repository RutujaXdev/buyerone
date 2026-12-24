import csv
import random
from datetime import date, timedelta

random.seed(42)  # same fake data on every run

FIRST = ["Aarav", "Priya", "Rohan", "Sneha", "Amit", "Neha", "Karan", "Pooja", "Vikram", "Anjali",
         "Rahul", "Divya", "Sanjay", "Meera", "Arjun", "Kavya", "Nikhil", "Isha", "Suresh", "Tanvi"]
LAST = ["Sharma", "Patil", "Reddy", "Iyer", "Deshmukh", "Gupta", "Nair", "Joshi", "Rao", "Kulkarni"]

def messy_phone(p):
    return random.choice([p, "+91" + p, "91-" + p, p[:5] + " " + p[5:]])

def messy_name(n):
    typo = n[:-1] if len(n) > 4 else n
    return random.choice([n, n.upper(), n.lower(), "  " + n + " ", typo])

def rand_date():
    return date(2026, 9, 1) + timedelta(days=random.randint(0, 90))

web, crm, walkin, truth = [], [], [], []

for i in range(1, 501):  # 500 real buyers
    name = f"{random.choice(FIRST)} {random.choice(LAST)}"
    phone = f"90000{i:05d}"  # made-up number
    email = f"{name.split()[0].lower()}{i}@example.com"
    if i > 1 and random.random() < 0.03:  # family members sharing one phone
        phone = f"90000{i - 1:05d}"

    for _ in range(random.randint(1, 6)):  # website visits
        rid = f"W{len(web) + 1}"
        web.append([rid, random.choice([email, email.upper(), ""]),
                    random.choice(["home", "pricing", "floor_plan", "contact"]), rand_date()])
        truth.append([rid, i])

    if random.random() < 0.6:  # CRM lead
        rid = f"C{len(crm) + 1}"
        crm.append([rid, messy_name(name), messy_phone(phone), random.choice([email, ""]),
                    random.choice(["Google Ads", "Facebook", "Referral", "Property Portal"]), rand_date()])
        truth.append([rid, i])

    if random.random() < 0.25:  # sales office walk-in
        rid = f"S{len(walkin) + 1}"
        typed = phone
        if random.random() < 0.05:  # receptionist mistypes the last digit
            typed = phone[:-1] + str((int(phone[-1]) + 5) % 10)
        walkin.append([rid, messy_name(name), messy_phone(typed),
                       random.choice(["2BHK", "3BHK", "Villa"]), rand_date()])
        truth.append([rid, i])

def save(file, header, rows):
    with open(file, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(header)
        out.writerows(rows)
    print(file, len(rows), "rows")

save("web_visits.csv", ["record_id", "email", "page", "visit_date"], web)
save("crm_leads.csv", ["record_id", "name", "phone", "email", "source", "created_date"], crm)
save("walkins.csv", ["record_id", "name", "phone", "interest", "visit_date"], walkin)
save("answer_key.csv", ["record_id", "true_buyer_id"], truth)
