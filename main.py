"""Unit converter: a small Flask app that serves index.html and a JSON API."""

from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)

# Each category maps unit -> (label, factor to the category's base unit).
# Temperature is handled separately because it is not a simple multiple.
CATEGORIES = {
    "length": {
        "label": "Length",
        "units": {
            "mm": ("Millimeter", 0.001),
            "cm": ("Centimeter", 0.01),
            "m": ("Meter", 1.0),
            "km": ("Kilometer", 1000.0),
            "in": ("Inch", 0.0254),
            "ft": ("Foot", 0.3048),
            "yd": ("Yard", 0.9144),
            "mi": ("Mile", 1609.344),
        },
    },
    "mass": {
        "label": "Mass",
        "units": {
            "mg": ("Milligram", 1e-6),
            "g": ("Gram", 0.001),
            "kg": ("Kilogram", 1.0),
            "t": ("Metric ton", 1000.0),
            "oz": ("Ounce", 0.028349523125),
            "lb": ("Pound", 0.45359237),
        },
    },
    "volume": {
        "label": "Volume",
        "units": {
            "ml": ("Milliliter", 0.001),
            "l": ("Liter", 1.0),
            "tsp": ("Teaspoon (US)", 0.00492892159375),
            "tbsp": ("Tablespoon (US)", 0.01478676478125),
            "cup": ("Cup (US)", 0.2365882365),
            "pt": ("Pint (US)", 0.473176473),
            "gal": ("Gallon (US)", 3.785411784),
        },
    },
    "area": {
        "label": "Area",
        "units": {
            "mm2": ("Square millimeter", 1e-6),
            "cm2": ("Square centimeter", 1e-4),
            "m2": ("Square meter", 1.0),
            "ha": ("Hectare", 10000.0),
            "km2": ("Square kilometer", 1e6),
            "ft2": ("Square foot", 0.09290304),
            "ac": ("Acre", 4046.8564224),
            "pyeong": ("Pyeong (평)", 3.305785124),
        },
    },
    "speed": {
        "label": "Speed",
        "units": {
            "m/s": ("Meter per second", 1.0),
            "km/h": ("Kilometer per hour", 1 / 3.6),
            "mph": ("Mile per hour", 0.44704),
            "kn": ("Knot", 0.514444444),
        },
    },
    "time": {
        "label": "Time",
        "units": {
            "s": ("Second", 1.0),
            "min": ("Minute", 60.0),
            "h": ("Hour", 3600.0),
            "d": ("Day", 86400.0),
            "wk": ("Week", 604800.0),
        },
    },
    "data": {
        "label": "Data",
        "units": {
            "B": ("Byte", 1.0),
            "KB": ("Kilobyte", 1e3),
            "MB": ("Megabyte", 1e6),
            "GB": ("Gigabyte", 1e9),
            "TB": ("Terabyte", 1e12),
            "KiB": ("Kibibyte", 1024.0),
            "MiB": ("Mebibyte", 1024.0**2),
            "GiB": ("Gibibyte", 1024.0**3),
        },
    },
    "temperature": {
        "label": "Temperature",
        "units": {
            "C": ("Celsius", None),
            "F": ("Fahrenheit", None),
            "K": ("Kelvin", None),
        },
    },
}


def _to_celsius(value: float, unit: str) -> float:
    if unit == "C":
        return value
    if unit == "F":
        return (value - 32) * 5 / 9
    return value - 273.15  # Kelvin


def _from_celsius(value: float, unit: str) -> float:
    if unit == "C":
        return value
    if unit == "F":
        return value * 9 / 5 + 32
    return value + 273.15  # Kelvin


def convert(category: str, value: float, from_unit: str, to_unit: str) -> float:
    """Convert `value` between two units of the same category."""
    if category not in CATEGORIES:
        raise ValueError(f"Unknown category: {category}")

    units = CATEGORIES[category]["units"]
    if from_unit not in units or to_unit not in units:
        raise ValueError(f"Unknown unit for {category}")

    if category == "temperature":
        celsius = _to_celsius(value, from_unit)
        if celsius < -273.15 - 1e-9:
            raise ValueError("Temperature is below absolute zero")
        return _from_celsius(celsius, to_unit)

    base = value * units[from_unit][1]
    return base / units[to_unit][1]


@app.after_request
def add_cors_headers(response):
    # Lets index.html work when opened from a file or another local dev server.
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response


@app.get("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/api/categories")
def categories():
    data = {
        key: {
            "label": cat["label"],
            "units": [{"id": uid, "label": u[0]} for uid, u in cat["units"].items()],
        }
        for key, cat in CATEGORIES.items()
    }
    return jsonify(data)


@app.get("/api/convert")
def api_convert():
    category = request.args.get("category", "")
    from_unit = request.args.get("from", "")
    to_unit = request.args.get("to", "")

    try:
        value = float(request.args.get("value", ""))
    except ValueError:
        return jsonify(error="Enter a valid number."), 400

    try:
        result = convert(category, value, from_unit, to_unit)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify(
        category=category,
        value=value,
        **{"from": from_unit, "to": to_unit},
        result=result,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
