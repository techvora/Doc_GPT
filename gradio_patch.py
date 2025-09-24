"""
Monkey patch for Gradio 4.44.0 to fix the TypeError: argument of type 'bool' is not iterable
This patch fixes the get_type function in gradio_client.utils to handle boolean schemas.
"""

import gradio_client.utils
from gradio_client.utils import APIInfoParseError


def patched_get_type(schema):
    """
    Patched version of get_type that handles boolean schemas.
    """
    # Handle the case where schema is a boolean instead of a dict
    if isinstance(schema, bool):
        return "boolean" if schema else "null"
    
    # Handle the case where schema is not a dict
    if not isinstance(schema, dict):
        return str(type(schema).__name__)
    
    # Original logic for dict schemas
    if "const" in schema:
        return "const"
    if "enum" in schema:
        return "enum"
    elif "type" in schema:
        return schema["type"]
    elif schema.get("$ref"):
        return "$ref"
    elif schema.get("oneOf"):
        return "oneOf"
    elif schema.get("anyOf"):
        return "anyOf"
    elif schema.get("allOf"):
        return "allOf"
    elif "type" not in schema:
        return {}
    else:
        raise APIInfoParseError(f"Cannot parse type for {schema}")


def apply_patch():
    """Apply the monkey patch to fix the Gradio bug."""
    gradio_client.utils.get_type = patched_get_type
    print("Applied Gradio patch for boolean schema handling")


if __name__ == "__main__":
    apply_patch()

