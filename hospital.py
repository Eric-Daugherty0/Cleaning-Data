#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# Name: Eric Daugherty
# Date: 04/16/2026
# Final Project - Hospital Data CSV
# Purpose: Normalize and clean hospital data for analysis
#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

import csv
from pathlib import Path
from collections import defaultdict


DATA_FILE = Path(__file__).resolve().parent / "hospital_data_native.csv"
OUTPUT_FILE = Path(__file__).resolve().parent / "normalized_hospital_data.csv"


# Loads the CSV and turns each row into a dictionary
def load_hospital_data():
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# Only keep ICD9 codes that start with "250"
def clean_icd9_code(code):
    return code if code and code.startswith("250") else None


# Only keep CPT4 codes that start with 99, 88, or 71
def clean_cpt4_code(code):
    if code and (code.startswith("99") or code.startswith("88") or code.startswith("71")):
        return code
    return None


# Convert gender text into numbers
def normalize_gender(g):
    g = g.strip().title()
    if g == "Female":
        return 1
    elif g == "Male":
        return 0
    elif g == "Other":
        return 2
    return None


# Convert numbers for mortality
def normalize_mortality(m):
    m = m.strip().title()
    if m == "Yes":
        return 0
    elif m == "No":
        return 1
    return None


# Convert numbers for readmissions
def normalize_readmissions(r):
    r = r.strip().title()
    if r == "Yes":
        return 0
    elif r == "No":
        return 1
    return None


# Group race into categories
def normalize_race(race):
    race = race.strip().title()
    if race in ("White", "Native American"):
        return 0
    elif race in ("Black", "Hispanic"):
        return 1
    elif race == "Asian":
        return 2
    return None


# Turn length of stay into categories
def normalize_los(los):
    try:
        los = int(los)
    except:
        return None

    if los < 0 or los > 50:
        return None
    elif los <= 5:
        return 1
    elif los <= 10:
        return 2
    elif los <= 25:
        return 3
    else:
        return 4


# Turn age into categories
def normalize_age(age):
    try:
        age = int(age)
    except:
        return None

    if age < 0 or age > 100:
        return None
    elif age < 20:
        return 0
    elif age <= 40:
        return 1
    elif age <= 65:
        return 2
    else:
        return 3


# Turn total charges into categories
def normalize_total_charges(ch):
    try:
        ch = float(ch)
    except:
        return None

    if ch < 1000 or ch > 200000:
        return None
    elif ch <= 10000:
        return 0
    elif ch <= 50000:
        return 1
    elif ch <= 100000:
        return 2
    else:
        return 3


# Clean one row of data
def clean_record(r):
    icd9 = clean_icd9_code(r["icd9_code"])
    cpt4 = clean_cpt4_code(r["cpt4_code"])

    if icd9 is None or cpt4 is None:
        return None

    cleaned = {
        "gender": normalize_gender(r["gender"]),
        "mortality": normalize_mortality(r["mortality"]),
        "readmissions": normalize_readmissions(r["readmissions"]),
        "race": normalize_race(r["race"]),
        "los": normalize_los(r["los"]),
        "age": normalize_age(r["age"]),
        "total_charges": normalize_total_charges(r["total_charges"]),
    }

    # If any value failed, remove the row
    if None in cleaned.values():
        return None

    return cleaned


# Count how many of each category we have
def generate_summary(records):
    summary = {
        "total_records": len(records),
        "gender_counts": defaultdict(int),
        "race_counts": defaultdict(int),
        "los_counts": defaultdict(int),
        "readmissions_counts": defaultdict(int),
        "mortality_counts": defaultdict(int),
        "age_counts": defaultdict(int),
    }

    for r in records:
        summary["gender_counts"][r["gender"]] += 1
        summary["race_counts"][r["race"]] += 1
        summary["los_counts"][r["los"]] += 1
        summary["readmissions_counts"][r["readmissions"]] += 1
        summary["mortality_counts"][r["mortality"]] += 1
        summary["age_counts"][r["age"]] += 1

    return summary


# Print results in order
def print_report(summary):
    print("\nSUMMARY REPORT")
    print(f"Total Records: {summary['total_records']}")

    print("\nGender:")
    for k in sorted(summary["gender_counts"]):
        print(f"{k}: {summary['gender_counts'][k]}")

    print("\nRace:")
    for k in sorted(summary["race_counts"]):
        print(f"{k}: {summary['race_counts'][k]}")

    print("\nLOS:")
    for k in sorted(summary["los_counts"]):
        print(f"{k}: {summary['los_counts'][k]}")

    print("\nReadmissions:")
    for k in sorted(summary["readmissions_counts"]):
        print(f"{k}: {summary['readmissions_counts'][k]}")

    print("\nMortality:")
    for k in sorted(summary["mortality_counts"]):
        print(f"{k}: {summary['mortality_counts'][k]}")

    print("\nAge:")
    for k in sorted(summary["age_counts"]):
        print(f"{k}: {summary['age_counts'][k]}")


# Save the report to a text file
def save_report(summary):
    with open("report.txt", "w") as f:
        f.write(f"Total Records: {summary['total_records']}\n\n")

        for key in summary:
            if key != "total_records":
                f.write(f"{key}:\n")
                for k in sorted(summary[key]):
                    f.write(f"{k}: {summary[key][k]}\n")
                f.write("\n")


# Save cleaned data to a new CSV
def export_to_csv(records):
    if not records:
        return

    with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


# Main program
def main():
    raw_data = load_hospital_data()

    cleaned_records = []

    for r in raw_data:
        cleaned = clean_record(r)
        if cleaned:
            cleaned_records.append(cleaned)

    summary = generate_summary(cleaned_records)

    print_report(summary)
    save_report(summary)
    export_to_csv(cleaned_records)


if __name__ == "__main__":
    main()