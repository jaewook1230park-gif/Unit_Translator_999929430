# Unit_Translator_999929430
Welcome to our unit translator!!
# Unit Converter

A small web app for converting between units. A Flask backend does the math and serves a single-page frontend.

## Features

- Categories: length, mass, volume, area, speed, time, data, temperature
- Live results as you type
- Swap units with one click, copy the result
- Light and dark mode (follows your system)
- Includes the Korean area unit pyeong (평)

## Requirements

- Python 3.9+

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

Open http://127.0.0.1:5000 in your browser.

## Project structure

```
unit-converter/
├── main.py            # Flask app, conversion logic, JSON API
├── index.html         # Frontend (HTML, CSS, JS in one file)
├── requirements.txt   # Python dependencies
└── README.md
```

## API

`GET /api/categories` returns every category with its units.

`GET /api/convert?category=length&value=5&from=km&to=mi`

```json
{ "category": "length", "value": 5.0, "from": "km", "to": "mi", "result": 3.1068559611866697 }
```

Invalid input returns HTTP 400 with `{ "error": "..." }`.

## Adding a unit

In `main.py`, add an entry to a category's `units` dictionary:

```python
"nmi": ("Nautical mile", 1852.0),   # label, factor to the base unit (meters)
```

Each factor is the number of base units in one of that unit. Temperature is the only category that uses formulas instead of factors.

## Notes

- Volume units are US customary.
- Data supports both decimal (KB, MB) and binary (KiB, MiB) units.
- The converter rejects temperatures below absolute zero.
