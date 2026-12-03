from typing import Any


def validate_feature_payload(features: dict[str, Any], schema: dict) -> list[str]:
    """Return validation errors for the model's declared feature schema."""
    errors: list[str] = []
    definitions = schema.get("features", [])
    if not isinstance(definitions, list) or not definitions:
        return ["The model metadata does not contain a valid non-empty feature schema."]

    allowed_names = {item.get("name") for item in definitions if isinstance(item, dict)}
    unknown = sorted(set(features) - allowed_names)
    if unknown:
        errors.append(f"Unknown feature(s): {', '.join(unknown)}")

    for item in definitions:
        if not isinstance(item, dict) or not item.get("name"):
            errors.append("Feature schema contains an invalid feature definition.")
            continue
        name = item["name"]
        required = item.get("required", True)
        if name not in features:
            if required:
                errors.append(f"Missing required feature: {name}")
            elif "default_value" not in item:
                errors.append(f"Optional feature '{name}' must define default_value in metadata when omitted.")
            else:
                value = item["default_value"]
                kind = item.get("type", "number")
                if kind in ("number", "float", "integer") and (isinstance(value, bool) or not isinstance(value, (int, float))):
                    errors.append(f"Default value for feature '{name}' must be numeric.")
            continue
        value = features[name]
        kind = item.get("type", "number")
        if value is None and not required:
            continue
        if kind in ("number", "float", "integer"):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors.append(f"Feature '{name}' must be numeric.")
            elif kind == "integer" and int(value) != value:
                errors.append(f"Feature '{name}' must be an integer.")
        elif kind in ("string", "category"):
            if not isinstance(value, str):
                errors.append(f"Feature '{name}' must be text.")
            categories = item.get("allowed_values")
            if isinstance(value, str) and categories and value not in categories:
                errors.append(f"Feature '{name}' must be one of: {', '.join(map(str, categories))}.")
        elif kind == "boolean":
            if not isinstance(value, bool):
                errors.append(f"Feature '{name}' must be true or false.")
        else:
            errors.append(f"Feature '{name}' uses unsupported schema type '{kind}'.")

        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if item.get("minimum") is not None and value < item["minimum"]:
                errors.append(f"Feature '{name}' must be at least {item['minimum']}.")
            if item.get("maximum") is not None and value > item["maximum"]:
                errors.append(f"Feature '{name}' must be no more than {item['maximum']}.")
    return errors


def feature_order(schema: dict) -> list[str]:
    return [item["name"] for item in schema.get("features", [])]
