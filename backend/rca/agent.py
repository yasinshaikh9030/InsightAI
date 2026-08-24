"""Evidence-first orchestration for RCA."""
import logging
from backend.rca.analysis import aggregate_metric, apply_scope_filters, comparison_periods, contributors, detect_metric, dimensions, driver_findings, extract_scope_filters, find_date_column, is_ranking_question, metric_aggregation, performance, ranking, requested_dimension
from backend.rca.reasoner import explain
from backend.rca.web_research import build_recommendations

logger = logging.getLogger(__name__)


def analyze(df, question: str) -> dict:
    if df.empty:
        raise ValueError("The selected dataset is empty.")
    metric = detect_metric(df, question)
    if not metric:
        numeric_columns = list(df.select_dtypes(include="number").columns)
        if not numeric_columns:
            return {"available_columns": list(df.columns), "analysis_scope": "Entire dataset", "performance_change": {"metric": "dataset", "current_value": len(df), "previous_value": 0, "absolute_change": 0, "percentage_change": None, "comparison": "Dataset overview", "direction": "information"}, "root_causes": [], "evidence": [], "recommendations": ["This dataset has no numeric columns to analyse. Choose a dataset with measures such as sales, quantity, price, or rating."], "analysis_notes": ["I could not calculate a business metric, so I returned the available dataset information."], "narrative": None}
        metric = numeric_columns[0]
    filters = extract_scope_filters(df, question, metric)
    scoped_df = apply_scope_filters(df, filters)
    if scoped_df.empty:
        scoped_df = df.copy()
        filters = {}
    scope_label = ", ".join(f"{column.replace('_', ' ')}: {', '.join(values)}" for column, values in filters.items()) or "Entire dataset"
    if is_ranking_question(question):
        dimension = requested_dimension(scoped_df, metric, question)
        if dimension:
            items = ranking(scoped_df, metric, dimension, question)
            direction_word = "lowest" if any(word in question.lower() for word in ("lowest", "bottom", "worst", "least")) else "highest"
            causes = [{"title": f"#{item['rank']} {item['entity']}", "observed_fact": f"{item['dimension'].replace('_', ' ').title()} has {metric.replace('_', ' ')} of {item['value']:,.2f}.", "possible_cause": None, "confidence": "High", "evidence": [{"type": "ranking", **item}]} for item in items]
            label = "average" if metric_aggregation(metric) == "mean" else "total"
            for cause in causes:
                cause["observed_fact"] = cause["observed_fact"].replace(f"has {metric.replace('_', ' ')}", f"has {label} {metric.replace('_', ' ')}")
            result = {"available_columns": list(df.columns), "analysis_scope": scope_label, "result_type": "descriptive", "performance_change": {"metric": metric, "aggregation": metric_aggregation(metric), "current_value": items[0]["value"] if items else 0, "previous_value": 0, "absolute_change": 0, "percentage_change": None, "comparison": f"{direction_word.title()} {label} {metric.replace('_', ' ')} by {dimension.replace('_', ' ')}", "direction": "ranking"}, "root_causes": causes, "evidence": [{"type": "ranking", **item} for item in items], "recommendations": [f"This is a ranking, not a root-cause conclusion. To investigate why, ask: 'Why is {metric.replace('_', ' ')} higher for {items[0]['entity'] if items else 'this entry'}?'"], "analysis_notes": ["Ranking is calculated from all rows in the selected scope.", "A ranking identifies what is highest or lowest; it cannot by itself establish a root cause."], "narrative": None}
            result["recommendations"] = build_recommendations(question, result)
            result["narrative"] = explain(question, result)
            return result
    date_col = find_date_column(scoped_df)
    if not date_col:
        total = aggregate_metric(scoped_df[metric], metric)
        result = {"available_columns": list(df.columns), "analysis_scope": scope_label, "performance_change": {"metric": metric, "current_value": round(total, 2), "previous_value": 0, "absolute_change": 0, "percentage_change": None, "comparison": "All available rows", "direction": "information"}, "root_causes": [], "evidence": [], "recommendations": ["Upload or select a dataset with a date column to investigate changes over time."], "analysis_notes": ["This dataset has no usable date column, so the result is an all-time total rather than a period comparison."], "narrative": None}
        result["recommendations"] = build_recommendations(question, result)
        result["narrative"] = explain(question, result)
        return result
    try:
        comparison = comparison_periods(scoped_df, date_col, question)
    except ValueError as exc:
        total = aggregate_metric(scoped_df[metric], metric)
        result = {"available_columns": list(df.columns), "analysis_scope": scope_label, "performance_change": {"metric": metric, "current_value": round(total, 2), "previous_value": 0, "absolute_change": 0, "percentage_change": None, "comparison": "Requested period unavailable", "direction": "information"}, "root_causes": [], "evidence": [], "recommendations": ["Choose a period that exists in the dataset, or ask a ranking or total question."], "analysis_notes": [str(exc)], "narrative": None}
        result["recommendations"] = build_recommendations(question, result)
        result["narrative"] = explain(question, result)
        return result
    if comparison.current.empty or comparison.previous.empty:
        total = aggregate_metric(scoped_df[metric], metric)
        result = {"available_columns": list(df.columns), "analysis_scope": scope_label, "performance_change": {"metric": metric, "current_value": round(total, 2), "previous_value": 0, "absolute_change": 0, "percentage_change": None, "comparison": "Insufficient comparison data", "direction": "information"}, "root_causes": [], "evidence": [], "recommendations": ["Choose another time period or upload data covering an earlier comparison period."], "analysis_notes": ["The requested period exists, but there are not enough rows in its comparison period."], "narrative": None}
        result["recommendations"] = build_recommendations(question, result)
        result["narrative"] = explain(question, result)
        return result
    summary = performance(metric, comparison)
    causes, evidence, recommendations = [], [], []
    if summary["direction"] != "decrease":
        result = {"available_columns": list(df.columns), "analysis_scope": scope_label, "performance_change": summary, "root_causes": [], "evidence": [], "recommendations": ["No decline was detected for this comparison. Choose a different period or metric."], "analysis_notes": comparison.notes}
        result["recommendations"] = build_recommendations(question, result)
        result["narrative"] = explain(question, result)
        return result
    # A question such as "Why did Product A decline?" must investigate that exact
    # product, rather than showing the same unfiltered product ranking each time.
    for dimension, entities in filters.items():
        for entity in entities:
            drivers = driver_findings(comparison.current, comparison.previous, dimension, entity)
            evidence_item = {"type": "requested_scope", "dimension": dimension, "entity": entity, "previous_value": summary["previous_value"], "current_value": summary["current_value"], "absolute_change": summary["absolute_change"], "percentage_change": summary["percentage_change"], "contribution_to_decline": 100.0, "drivers": drivers}
            evidence.append(evidence_item)
            cause = {"title": f"Selected {dimension.replace('_', ' ')}: {entity}", "observed_fact": f"Within the requested scope, {metric.replace('_', ' ')} decreased {abs(summary['percentage_change'] or 0):.1f}%.", "possible_cause": None, "confidence": "Medium", "evidence": [evidence_item]}
            meaningful = [driver for driver in drivers if abs(driver["percentage_change"]) >= 5]
            if meaningful:
                driver = max(meaningful, key=lambda item: abs(item["percentage_change"]))
                direction = "decreased" if driver["percentage_change"] < 0 else "increased"
                cause["possible_cause"] = f"{driver['driver'].replace('_', ' ').title()} {direction} by {abs(driver['percentage_change']):.1f}% within the requested scope; this is a possible driver, not proof of causation."
                cause["confidence"] = "High" if driver["driver"].lower() in ("inventory", "stock", "quantity", "units") else "Medium"
            causes.append(cause)
    for dimension in dimensions(scoped_df, metric):
        if dimension in filters:
            continue
        for item in contributors(comparison.current, comparison.previous, metric, dimension):
            drivers = driver_findings(comparison.current, comparison.previous, dimension, item["entity"])
            evidence_item = {"type": "contributor", **item, "drivers": drivers}
            evidence.append(evidence_item)
            cause = {"title": f"{item['dimension'].replace('_', ' ').title()}: {item['entity']}", "observed_fact": f"{metric.replace('_', ' ').title()} decreased {abs(item['percentage_change'] or 0):.1f}% and accounted for {item['contribution_to_decline']:.1f}% of the recorded decline.", "possible_cause": None, "confidence": "High" if item["contribution_to_decline"] >= 35 else "Medium", "evidence": [evidence_item]}
            meaningful = [d for d in drivers if abs(d["percentage_change"]) >= 5]
            if meaningful:
                driver = max(meaningful, key=lambda d: abs(d["percentage_change"]))
                direction = "decreased" if driver["percentage_change"] < 0 else "increased"
                cause["possible_cause"] = f"{driver['driver'].replace('_', ' ').title()} {direction} by {abs(driver['percentage_change']):.1f}% for this contributor; this is a data-supported possible driver, not proof of causation."
                cause["confidence"] = "High" if driver["driver"].lower() in ("inventory", "stock", "quantity", "units") else "Medium"
                if "inventory" in driver["driver"].lower() or "stock" in driver["driver"].lower():
                    recommendations.append(f"Review availability and replenishment for {item['entity']}.")
                elif "price" in driver["driver"].lower() or "discount" in driver["driver"].lower():
                    recommendations.append(f"Review pricing and promotion strategy for {item['entity']}.")
            causes.append(cause)
    causes = sorted(causes, key=lambda c: c["evidence"][0]["contribution_to_decline"], reverse=True)[:5]
    if not causes:
        recommendations.append("Investigate additional dimensions or collect product, region, inventory, or pricing attributes.")
    result = {"available_columns": list(df.columns), "analysis_scope": scope_label, "performance_change": summary, "root_causes": causes, "evidence": evidence[:12], "recommendations": list(dict.fromkeys(recommendations))[:5], "analysis_notes": comparison.notes}
    result["recommendations"] = build_recommendations(question, result)
    result["narrative"] = explain(question, result)
    return result
