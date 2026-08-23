from collections.abc import Mapping


def parse_vehicle_input(form: Mapping[str, str]) -> dict[str, float | int]:
    try:
        data = {
            "mpg": float(form["mpg"]),
            "cylinders": int(form["cylinders"]),
            "displacement": float(form["displacement"]),
            "acceleration": float(form["acceleration"]),
            "model_year": int(form["model_year"]),
        }
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("يرجى إدخال قيم رقمية صحيحة في جميع الحقول") from exc

    ranges = {
        "mpg": (10, 50, "قيمة MPG يجب أن تكون بين 10 و 50"),
        "cylinders": (4, 12, "عدد الاسطوانات يجب أن يكون بين 4 و 12"),
        "displacement": (50, 500, "سعة المحرك يجب أن تكون بين 50 و 500"),
        "acceleration": (5, 25, "قيمة التسارع يجب أن تكون بين 5 و 25"),
        "model_year": (1970, 2025, "سنة الصنع يجب أن تكون بين 1970 و 2025"),
    }

    for field, (minimum, maximum, message) in ranges.items():
        if not minimum <= data[field] <= maximum:
            raise ValueError(message)

    return data
