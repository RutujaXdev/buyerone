import csv
from collections import Counter, defaultdict
from itertools import combinations

def load(file):
    with open(file, newline="") as f:
        return list(csv.DictReader(f))

def save(file, rows):
    with open(file, "w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

# ---------- 1. Load and clean ----------
records = load("web_visits.csv") + load("crm_leads.csv") + load("walkins.csv")
for r in records:
    r["email"] = r.get("email", "").strip().lower()
    digits = "".join(c for c in r.get("phone", "") if c.isdigit())
    r["phone"] = digits[-10:]  # drop +91, spaces and dashes
    r["name"] = " ".join(r.get("name", "").split()).title()

# ---------- 2. Match: same phone or same email = same buyer ----------
parent = {r["record_id"]: r["record_id"] for r in records}

def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

seen = {}
for r in records:
    for key in ("phone", "email"):
        if r[key]:
            first = seen.setdefault((key, r[key]), r["record_id"])
            parent[find(r["record_id"])] = find(first)

groups = defaultdict(list)
for r in records:
    # a website visit with no email is anonymous, so it cannot become a profile
    if r["email"] or r["phone"]:
        groups[find(r["record_id"])].append(r)

# ---------- 3. One profile per buyer, with a lead score ----------
buyers = []
for n, rows in enumerate(groups.values(), 1):
    web = [r for r in rows if r["record_id"].startswith("W")]
    crm = [r for r in rows if r["record_id"].startswith("C")]
    walk = [r for r in rows if r["record_id"].startswith("S")]
    high = sum(r["page"] in ("pricing", "floor_plan") for r in web)

    if walk or (crm and high >= 2):
        score = "Hot"
    elif crm or high:
        score = "Warm"
    else:
        score = "Cold"

    buyers.append({
        "buyer_id": f"B{n:04d}",
        "name": next((r["name"] for r in crm + walk), "Unknown"),
        "phone": next((r["phone"] for r in crm + walk), ""),
        "email": next((r["email"] for r in rows if r["email"]), ""),
        "source": crm[0]["source"] if crm else ("Walk-in" if walk else "Website"),
        "interest": walk[0]["interest"] if walk else "",
        "web_visits": len(web),
        "high_intent_visits": high,
        "in_crm": int(bool(crm)),
        "walked_in": int(bool(walk)),
        "lead_score": score,
    })
save("buyers.csv", buyers)

# ---------- 4. Data quality ----------
anonymous = sum(not (r["email"] or r["phone"]) for r in records)
save("quality_report.csv", [
    {"check": "Total records", "count": len(records)},
    {"check": "Anonymous website visits", "count": anonymous},
    {"check": "CRM leads without email",
     "count": sum(r["record_id"].startswith("C") and not r["email"] for r in records)},
    {"check": "Duplicate records merged", "count": len(records) - anonymous - len(groups)},
])

# ---------- 5. Accuracy, checked against the answer key ----------
truth = {r["record_id"]: r["true_buyer_id"] for r in load("answer_key.csv")}

def pairs(clusters):
    return {p for c in clusters for p in combinations(sorted(c), 2)}

found = pairs([[r["record_id"] for r in g] for g in groups.values()])
actual_groups = defaultdict(list)
for g in groups.values():
    for r in g:
        actual_groups[truth[r["record_id"]]].append(r["record_id"])
actual = pairs(actual_groups.values())

precision = len(found & actual) / len(found)
recall = len(found & actual) / len(actual)
save("accuracy.csv", [
    {"metric": "Precision (merges that were correct)", "value": round(precision, 4)},
    {"metric": "Recall (true matches that were found)", "value": round(recall, 4)},
])

print("Buyer profiles:", len(buyers))
print("Lead scores:", dict(Counter(b["lead_score"] for b in buyers)))
print(f"Precision: {precision:.1%}   Recall: {recall:.1%}   (identifiable records only)")
