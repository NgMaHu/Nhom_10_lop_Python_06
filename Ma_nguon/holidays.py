"""Nguồn dữ liệu ngày nghỉ tham khảo: https://date.nager.at/"""
import json
import os
from datetime import date
from urllib.request import urlopen
from storage import save_json, load_json

URL = "https://date.nager.at/api/v3/PublicHolidays/{}/VN"


def clean(rows, year):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Nguồn không có lịch lễ.")
    items = set()
    for row in rows:
        if not isinstance(row, dict) or row.get("countryCode") != "VN":
            raise ValueError("Dữ liệu không đúng quốc gia.")
        day = date.fromisoformat(row.get("date") or "")
        name = row.get("localName") or row.get("name")
        if day.year != year or not isinstance(name, str) or not name.strip():
            raise ValueError("Thiếu tên hoặc sai năm.")
        items.add((day.isoformat(), " ".join(name.split())))
    return [{"date": d, "name": n} for d, n in sorted(items)]


def path(kho):
    return os.path.join(kho.thu_muc, "ngayle.json")


def fetch(kho, year):
    with urlopen(URL.format(year), timeout=8) as response:
        rows = clean(json.load(response), year)
    save_json(path(kho), rows)
    return len(rows)


def matches(kho, classes):
    result = []
    for row in load_json(path(kho)):
        day = date.fromisoformat(row["date"])
        codes = [c.ma_lop for c in classes if any(b.thu == day.weekday()+2 for b in c.buoi_hoc)]
        if codes:
            result.append(f"{day:%d/%m/%Y}   {row['name']}   •   {', '.join(codes)}")
    return result
