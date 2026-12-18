"""Validation and safe assignment for literal native Edit values."""
import unicodedata

MAX_NATIVE_TEXT = 16384


def validate_native_text(value: str, *, allow_empty: bool = True) -> str:
    if not isinstance(value, str):
        raise ValueError("Text value must be a string.")
    if len(value) > MAX_NATIVE_TEXT:
        raise ValueError(f"Text value must be at most {MAX_NATIVE_TEXT} Unicode characters.")
    if not allow_empty and not value:
        raise ValueError("Text value must not be empty.")
    for char in value:
        category = unicodedata.category(char)
        if char == "\0" or category == "Cs" or (category == "Cc" and char not in "\t\n\r"):
            raise ValueError("Text contains an unsupported control character or unpaired surrogate.")
    return value


def normalize_line_endings(value: str) -> str:
    return value.replace("\r\n", "\n").replace("\r", "\n")


def assign_value(control, value: str) -> None:
    from .models import PadError

    validate_native_text(value)
    try:
        if bool(control.element_info.element.CurrentIsPassword):
            raise PadError("PROTECTED", "Password controls are not supported.")
    except PadError:
        raise
    except Exception as exc:
        raise PadError("FIELD_STATE_UNAVAILABLE", "Could not verify whether the native field is protected.") from exc

    try:
        pattern = control.iface_value
        if bool(pattern.CurrentIsReadOnly):
            raise PadError("FIELD_READ_ONLY", "Native ValuePattern is read-only.")
    except PadError:
        raise
    except Exception as exc:
        raise PadError("VALUE_PATTERN_UNAVAILABLE", "Native ValuePattern is unavailable.") from exc

    try:
        pattern.SetValue(value)
        actual = pattern.CurrentValue
    except Exception as exc:
        raise PadError("FIELD_ASSIGNMENT_FAILED", "Native ValuePattern assignment or readback failed.") from exc
    if not isinstance(actual, str) or normalize_line_endings(actual) != normalize_line_endings(value):
        raise PadError("FIELD_NOT_VERIFIED", "Native field value did not match the requested text.")
