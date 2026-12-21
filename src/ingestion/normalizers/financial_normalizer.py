def normalize_financial_value(value, unit):

    if value is None:
        return None

    unit = unit.lower().strip()

    if unit in ["inr crore", "crore"]:

        return float(value)

    if unit in ["inr lakh", "lakh"]:

        return float(value) / 100

    if unit in ["inr million", "million"]:

        return float(value) / 10

    if unit in ["inr", "rupees"]:

        return float(value) / 10000000

    raise ValueError(
        f"Unsupported financial unit: {unit}"
    )


def normalize_financial_year(year):

    year = year.replace("FY", "").strip()

    return year
