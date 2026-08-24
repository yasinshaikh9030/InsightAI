"""Pure numerical tools used by the RCA agent. No LLM calls live here."""
from __future__ import annotations
import calendar
import re
from dataclasses import dataclass
from typing import Optional
import pandas as pd

METRIC_ALIASES = {
    "sales": ("sales", "revenue", "gross_income", "total_sales", "amount"),
    "revenue": ("revenue", "sales", "gross_income", "total_sales", "amount"),
    "quantity": ("quantity", "units", "units_sold"),
    "orders": ("orders", "order_count"),
    "profit": ("gross_income", "profit", "margin", "gross_margin"),
    "income": ("gross_income", "income", "profit"),
    "rating": ("rating", "score", "satisfaction"),
    "price": ("unit_price", "price", "selling_price"),
    "cost": ("cogs", "cost", "cost_of_goods"),
    "margin": ("gross_margin_percentage", "margin", "gross_income"),
}
DIMENSION_HINTS = ("product", "category", "region", "state", "store", "branch", "city", "channel", "segment", "customer")
DRIVER_HINTS = ("inventory", "stock", "price", "discount", "marketing", "spend", "orders", "customers", "quantity", "units")
AVERAGE_METRIC_HINTS = ("price", "rating", "margin", "percentage", "rate", "score")


@dataclass
class Comparison:
    current: pd.DataFrame
    previous: pd.DataFrame
    label: str
    notes: list[str]


def find_date_column(df: pd.DataFrame) -> Optional[str]:
    named = next((c for c in df.columns if "date" in c.lower() or "time" in c.lower()), None)
    if named:
        return named
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
    return None


def detect_metric(df: pd.DataFrame, question: str) -> Optional[str]:
    lower = question.lower()
    # Prefer an exact dataset field mentioned by the user, so questions about
    # profit, margin, or another uploaded numeric field do not silently become sales.
    for column in df.select_dtypes(include="number").columns:
        if re.search(rf"\b{re.escape(column.lower().replace('_', ' '))}\b", lower):
            return column
    for intent, aliases in METRIC_ALIASES.items():
        if intent in lower:
            return next((c for c in aliases if c in df.columns and pd.api.types.is_numeric_dtype(df[c])), None)
    preferred = ("sales", "revenue", "gross_income", "total_sales", "amount", "quantity")
    return next((c for c in preferred if c in df.columns and pd.api.types.is_numeric_dtype(df[c])), None)


def extract_scope_filters(df: pd.DataFrame, question: str, metric: str) -> dict[str, list[str]]:
    """Match explicitly named categorical values in the question, case-insensitively."""
    lower = question.lower()
    matches: dict[str, list[str]] = {}
    for column in dimensions(df, metric):
        values = df[column].dropna().astype(str).unique()
        # Very short values (for example a product code "A") create accidental matches.
        found = [value for value in values if len(value.strip()) >= 2 and re.search(rf"(?<!\w){re.escape(value.lower())}(?!\w)", lower)]
        if found:
            matches[column] = found
    return matches


def apply_scope_filters(df: pd.DataFrame, filters: dict[str, list[str]]) -> pd.DataFrame:
    scoped = df
    for column, values in filters.items():
        scoped = scoped[scoped[column].astype(str).str.casefold().isin({v.casefold() for v in values})]
    return scoped.copy()


def comparison_periods(df: pd.DataFrame, date_col: str, question: str) -> Comparison:
    work = df.copy()
    work[date_col] = pd.to_datetime(work[date_col], errors="coerce")
    work = work.dropna(subset=[date_col])
    if work.empty:
        raise ValueError("The dataset does not contain usable dates for comparison.")
    question_l = question.lower()
    month_matches = [(match.start(), index) for index, name in enumerate(calendar.month_name) if name for match in [re.search(rf"\b{name.lower()}\b", question_l)] if match]
    requested_months = [index for _, index in sorted(month_matches)]
    years = re.findall(r"\b(20\d{2})\b", question_l)
    target_year = int(years[0]) if years else None
    if len(requested_months) >= 2 and (" vs " in question_l or " versus " in question_l or " compared" in question_l):
        current_month, previous_month = requested_months[0], requested_months[1]
        candidates = work[work[date_col].dt.month.isin([current_month, previous_month])]
        if target_year:
            candidates = candidates[candidates[date_col].dt.year == target_year]
        if candidates.empty:
            raise ValueError("The requested comparison months are not present in this dataset.")
        year = int(candidates[date_col].dt.year.max())
        current = work[(work[date_col].dt.year == year) & (work[date_col].dt.month == current_month)]
        previous = work[(work[date_col].dt.year == year) & (work[date_col].dt.month == previous_month)]
        return Comparison(current, previous, f"{calendar.month_name[current_month]} {year} vs {calendar.month_name[previous_month]} {year}", [])
    requested_month = requested_months[0] if requested_months else None
    if requested_month:
        candidates = work[work[date_col].dt.month == requested_month]
        if target_year:
            candidates = candidates[candidates[date_col].dt.year == target_year]
        if candidates.empty:
            raise ValueError("The requested month is not present in this dataset.")
        current_year = int(candidates[date_col].dt.year.max())
        current = work[(work[date_col].dt.year == current_year) & (work[date_col].dt.month == requested_month)]
        previous_month = requested_month - 1 or 12
        previous_year = current_year if requested_month > 1 else current_year - 1
        previous = work[(work[date_col].dt.year == previous_year) & (work[date_col].dt.month == previous_month)]
        return Comparison(current, previous, f"{calendar.month_name[requested_month]} {current_year} vs {calendar.month_name[previous_month]} {previous_year}", [])
    periods = work[date_col].dt.to_period("M")
    current_period = periods.max()
    previous_period = current_period - 1
    return Comparison(work[periods == current_period], work[periods == previous_period], f"{current_period.strftime('%B %Y')} vs {previous_period.strftime('%B %Y')}", ["No period was specified; compared the latest month with its preceding month."])


def pct_change(current: float, previous: float) -> Optional[float]:
    return None if previous == 0 else round((current - previous) / abs(previous) * 100, 2)


def metric_aggregation(metric: str) -> str:
    """Prices, ratings and percentages are measures, not totals."""
    return "mean" if any(hint in metric.lower() for hint in AVERAGE_METRIC_HINTS) else "sum"


def aggregate_metric(values: pd.Series, metric: str) -> float:
    return float(values.mean() if metric_aggregation(metric) == "mean" else values.sum())


def performance(metric: str, comparison: Comparison) -> dict:
    current = aggregate_metric(comparison.current[metric], metric)
    previous = aggregate_metric(comparison.previous[metric], metric)
    return {"metric": metric, "aggregation": metric_aggregation(metric), "current_value": round(current, 2), "previous_value": round(previous, 2), "absolute_change": round(current - previous, 2), "percentage_change": pct_change(current, previous), "comparison": comparison.label, "direction": "decrease" if current < previous else "increase" if current > previous else "no change"}


def dimensions(df: pd.DataFrame, metric: str) -> list[str]:
    candidates = []
    for column in df.columns:
        if column == metric or pd.api.types.is_numeric_dtype(df[column]) or "date" in column.lower() or "time" in column.lower() or "id" in column.lower():
            continue
        unique = df[column].nunique(dropna=True)
        # Include any practical categorical field (payment, gender, etc.), not
        # only pre-named business dimensions. High-cardinality text is excluded.
        if 1 < unique <= 50:
            candidates.append(column)
    return sorted(candidates, key=lambda column: (not any(h in column.lower() for h in DIMENSION_HINTS), column))[:8]


def is_ranking_question(question: str) -> bool:
    return any(word in question.lower() for word in ("highest", "lowest", "top", "bottom", "best", "worst", "most", "least", "rank"))


def requested_dimension(df: pd.DataFrame, metric: str, question: str) -> Optional[str]:
    lower = question.lower()
    available = dimensions(df, metric)
    for column in available:
        readable = column.lower().replace("_", " ")
        if readable in lower or column.lower() in lower:
            return column
    return available[0] if available else None


def ranking(df: pd.DataFrame, metric: str, dimension: str, question: str) -> list[dict]:
    grouped = df.groupby(dimension, dropna=False)[metric].agg(metric_aggregation(metric)).sort_values(ascending=any(word in question.lower() for word in ("lowest", "bottom", "worst", "least")))
    return [{"dimension": dimension, "entity": str(entity), "value": round(float(value), 2), "rank": index + 1} for index, (entity, value) in enumerate(grouped.head(5).items())]


def contributors(current: pd.DataFrame, previous: pd.DataFrame, metric: str, dimension: str) -> list[dict]:
    current_values = current.groupby(dimension, dropna=False)[metric].agg(metric_aggregation(metric))
    previous_values = previous.groupby(dimension, dropna=False)[metric].agg(metric_aggregation(metric))
    values = pd.concat([previous_values.rename("previous"), current_values.rename("current")], axis=1).fillna(0)
    values["change"] = values["current"] - values["previous"]
    total_decline = abs(float(values.loc[values.change < 0, "change"].sum()))
    result = []
    for entity, row in values.sort_values("change").head(3).iterrows():
        if row.change >= 0:
            continue
        contribution = round(abs(float(row.change)) / total_decline * 100, 2) if total_decline else 0
        result.append({"dimension": dimension, "entity": str(entity), "previous_value": round(float(row.previous), 2), "current_value": round(float(row.current), 2), "absolute_change": round(float(row.change), 2), "percentage_change": pct_change(float(row.current), float(row.previous)), "contribution_to_decline": contribution})
    return result


def driver_findings(current: pd.DataFrame, previous: pd.DataFrame, dimension: str, entity: str) -> list[dict]:
    current_subset = current[current[dimension].astype(str) == entity]
    previous_subset = previous[previous[dimension].astype(str) == entity]
    findings = []
    for column in current.columns:
        if column not in previous.columns or not pd.api.types.is_numeric_dtype(current[column]):
            continue
        if not any(h in column.lower() for h in DRIVER_HINTS):
            continue
        before, after = aggregate_metric(previous_subset[column], column), aggregate_metric(current_subset[column], column)
        change = pct_change(after, before)
        if change is not None:
            findings.append({"driver": column, "previous_value": round(before, 2), "current_value": round(after, 2), "percentage_change": change})
    return findings
