from __future__ import annotations

import csv
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "budget-planner-secret-key"

DATA_FILE = Path("data") / "budget_entries.csv"
FIELDNAMES = ["id", "date", "type", "amount", "description"]
VALID_TYPES = {"Ienakums", "Izdevums"}


def ensure_storage() -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()


def load_entries() -> list[dict]:
    ensure_storage()
    entries: list[dict] = []

    with DATA_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                amount = float(row["amount"])
                parsed_date = datetime.strptime(row["date"], "%Y-%m-%d").date()
            except (KeyError, TypeError, ValueError):
                continue

            entry_type = row.get("type", "")
            if entry_type not in VALID_TYPES:
                continue

            entries.append(
                {
                    "id": row.get("id") or uuid4().hex,
                    "date": parsed_date.isoformat(),
                    "type": entry_type,
                    "amount": amount,
                    "description": row.get("description", "").strip(),
                }
            )

    entries.sort(key=lambda item: (item["date"], item["id"]), reverse=True)
    return entries


def save_entries(entries: list[dict]) -> None:
    ensure_storage()
    with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        for entry in sorted(entries, key=lambda item: (item["date"], item["id"])):
            writer.writerow(
                {
                    "id": entry["id"],
                    "date": entry["date"],
                    "type": entry["type"],
                    "amount": f"{entry['amount']:.2f}",
                    "description": entry["description"],
                }
            )


def calculate_summary(entries: list[dict]) -> dict:
    income = sum(entry["amount"] for entry in entries if entry["type"] == "Ienakums")
    expenses = sum(entry["amount"] for entry in entries if entry["type"] == "Izdevums")
    return {
        "income": income,
        "expenses": expenses,
        "balance": income - expenses,
        "count": len(entries),
    }


def build_chart_data(entries: list[dict]) -> dict:
    today = datetime.today().date()
    last_days = [(today - timedelta(days=offset)).isoformat() for offset in range(6, -1, -1)]
    income_by_day = {day: 0.0 for day in last_days}
    expense_by_day = {day: 0.0 for day in last_days}
    category_expenses: dict[str, float] = defaultdict(float)

    for entry in entries:
        entry_date = entry["date"]
        if entry_date in income_by_day:
            if entry["type"] == "Ienakums":
                income_by_day[entry_date] += entry["amount"]
            else:
                expense_by_day[entry_date] += entry["amount"]

        if entry["type"] == "Izdevums":
            category_expenses[entry["description"]] += entry["amount"]

    top_categories = sorted(
        category_expenses.items(),
        key=lambda item: item[1],
        reverse=True,
    )[:5]

    return {
        "series": {
            "labels": last_days,
            "income": [round(income_by_day[day], 2) for day in last_days],
            "expenses": [round(expense_by_day[day], 2) for day in last_days],
        },
        "distribution": {
            "income": round(sum(entry["amount"] for entry in entries if entry["type"] == "Ienakums"), 2),
            "expenses": round(sum(entry["amount"] for entry in entries if entry["type"] == "Izdevums"), 2),
        },
        "categories": {
            "labels": [label for label, _ in top_categories],
            "amounts": [round(value, 2) for _, value in top_categories],
        },
    }


def filter_entries(entries: list[dict], filter_type: str, search: str) -> list[dict]:
    normalized_search = search.strip().lower()
    filtered = entries

    if filter_type in VALID_TYPES:
        filtered = [entry for entry in filtered if entry["type"] == filter_type]

    if normalized_search:
        filtered = [
            entry
            for entry in filtered
            if normalized_search in entry["description"].lower()
            or normalized_search in entry["date"]
        ]

    return filtered


def parse_form(form_data) -> tuple[dict | None, list[str]]:
    entry_type = form_data.get("tips", "").strip()
    raw_amount = form_data.get("summa", "").strip().replace(",", ".")
    description = form_data.get("apraksts", "").strip()
    entry_date = form_data.get("datums", "").strip()
    errors: list[str] = []

    if entry_type not in VALID_TYPES:
        errors.append("Izvelies derigu ieraksta tipu.")

    try:
        amount = float(raw_amount)
        if amount <= 0:
            errors.append("Summai jabut lielakai par 0.")
    except ValueError:
        errors.append("Summai jabut derigam skaitlim.")
        amount = 0.0

    try:
        parsed_date = datetime.strptime(entry_date, "%Y-%m-%d").date()
    except ValueError:
        errors.append("Izvelies derigu datumu.")
        parsed_date = datetime.today().date()

    if not description:
        errors.append("Apraksts nedrikst but tuks.")

    if len(description) > 120:
        errors.append("Apraksts nedrikst parsniegt 120 simbolus.")

    if errors:
        return None, errors

    entry = {
        "id": uuid4().hex,
        "date": parsed_date.isoformat(),
        "type": entry_type,
        "amount": round(amount, 2),
        "description": description,
    }
    return entry, []


@app.template_filter("currency")
def currency_filter(value: float) -> str:
    return f"{value:,.2f} EUR".replace(",", " ").replace(".", ",")


@app.route("/")
def index():
    entries = load_entries()
    filter_type = request.args.get("tips", "").strip()
    search = request.args.get("meklet", "").strip()
    filtered_entries = filter_entries(entries, filter_type, search)

    return render_template(
        "index.html",
        entries=filtered_entries,
        summary=calculate_summary(filtered_entries),
        all_summary=calculate_summary(entries),
        chart_data=build_chart_data(entries),
        filter_type=filter_type,
        search=search,
        today=datetime.today().date().isoformat(),
        recent_entries=entries[:5],
    )


@app.route("/pievienot", methods=["POST"])
def pievienot():
    entries = load_entries()
    entry, errors = parse_form(request.form)

    if errors:
        for error in errors:
            flash(error, "error")
        return redirect(url_for("index"))

    entries.append(entry)
    save_entries(entries)
    flash("Ieraksts veiksmigi pievienots.", "success")
    return redirect(url_for("index"))


@app.route("/dzest/<entry_id>", methods=["POST"])
def dzest(entry_id: str):
    entries = load_entries()
    updated_entries = [entry for entry in entries if entry["id"] != entry_id]

    if len(updated_entries) == len(entries):
        flash("Ieraksts netika atrasts.", "error")
    else:
        save_entries(updated_entries)
        flash("Ieraksts dzests.", "success")

    return redirect(url_for("index"))


@app.route("/bilance")
def bilance():
    entries = load_entries()
    summary = calculate_summary(entries)
    income_entries = [entry for entry in entries if entry["type"] == "Ienakums"]
    expense_entries = [entry for entry in entries if entry["type"] == "Izdevums"]

    return render_template(
        "bilance.html",
        summary=summary,
        chart_data=build_chart_data(entries),
        income_entries=income_entries,
        expense_entries=expense_entries,
    )


if __name__ == "__main__":
    ensure_storage()
    app.run(debug=True)
