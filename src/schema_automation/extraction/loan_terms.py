"""Datos de préstamos que se leen de la letra chica de la landing."""

from __future__ import annotations

import re
from typing import Dict, List, Optional

# Monto en formato argentino: punto de miles y coma decimal ("$20.000.000",
# "$10.000,50"), o sin separador de miles ("$95000", en los legales de
# con-respaldo). La primera alternativa exige al menos un grupo ".ddd": si no,
# leería "950" de "$95000". El punto final de una oración no se captura.
_AMOUNT = r"\$\s*(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)"

# Frase de los legales de Naranja X: "Monto mínimo del préstamo: $10.000.
# Monto máximo del préstamo: $20.000.000 (ambos sujetos a calificación
# crediticia)". Se busca la frase de los legales y no la tabla de
# características, porque la tabla no siempre trae el mínimo.
_MIN_RE = re.compile(r"monto\s+m[ií]nimo\s+del\s+pr[ée]stamo\s*:?\s*" + _AMOUNT, re.IGNORECASE)
_MAX_RE = re.compile(r"monto\s+m[áa]ximo\s+del\s+pr[ée]stamo\s*:?\s*" + _AMOUNT, re.IGNORECASE)


def _parse_amount(raw: str) -> float:
    return float(raw.replace(".", "").replace(",", "."))


def _as_number(value: float):
    return int(value) if value.is_integer() else value


def _amounts(pattern: re.Pattern, text: str) -> List[float]:
    return [_parse_amount(match.group(1)) for match in pattern.finditer(text)]


def extract_loan_amount_range(text: Optional[str]) -> Optional[Dict[str, float]]:
    """Devuelve {"minValue", "maxValue"} leídos de los legales, o None.

    La landing repite los legales una vez por emisora. Si los valores
    difieren, el rango toma el mínimo más bajo y el máximo más alto.
    Devuelve None si falta alguno de los dos o si el mínimo no es menor
    que el máximo: sin el dato completo en la página no se emite el rango.
    """
    if not text:
        return None
    mins = _amounts(_MIN_RE, text)
    maxs = _amounts(_MAX_RE, text)
    if not mins or not maxs:
        return None
    low, high = min(mins), max(maxs)
    if low <= 0 or low >= high:
        return None
    return {"minValue": _as_number(low), "maxValue": _as_number(high)}
