from src.config import INPUT_FIELDS


def validate_and_format_inputs(input_vars):
    clean_data = {}
    errors = []

    for label, key, min_val, max_val, default in INPUT_FIELDS:
        try:
            val = float(input_vars[key].get())
            if val < min_val:
                val = min_val
                input_vars[key].set(str(min_val))
            elif val > max_val:
                val = max_val
                input_vars[key].set(str(max_val))
            clean_data[key] = val
        except ValueError:
            errors.append(f"{label} must be a number")

    if errors:
        raise ValueError("\n".join(errors))

    return clean_data


def get_recommendations(palatability_score, quality_grade):
    recommendations = []

    if palatability_score < 3.0:
        recommendations.append("Low Palatability: Consider increasing fat content or adding palatants.")
    elif palatability_score < 4.0:
        recommendations.append("Moderate Palatability: Slight adjustments to cooking temp may help.")
    else:
        recommendations.append("High Palatability: Animals should find this formulation very tasty.")

    if quality_grade == "C":
        recommendations.append("Quality Concern: Check moisture levels and protein sources.")
    elif quality_grade == "B":
        recommendations.append("Good Quality: Fine-tuning drying temperature could optimize shelf life.")
    elif quality_grade == "A":
        recommendations.append("Excellent Quality: This formulation meets high standards.")

    return recommendations
