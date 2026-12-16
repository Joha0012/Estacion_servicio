import math


def _number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def calcular_planilla(data):
    factor = _number(data.get("factor"))
    factor_valido = factor is not None and factor > 0
    operador = data.get("operador", "divide")
    if operador not in ("divide", "multiply"):
        raise ValueError("El operador debe ser 'divide' o 'multiply'.")

    pumps = data.get("surtidores", [])
    if not isinstance(pumps, list):
        raise ValueError("surtidores debe ser una lista.")

    resultado_surtidores = []
    total_litros = 0.0
    total_monto = 0.0

    for pump in pumps:
        if not isinstance(pump, dict):
            raise ValueError("Cada surtidor debe ser un objeto.")
        inicio_raw = pump.get("inicio", "")
        fin_raw = pump.get("fin", "")
        inicio = _number(inicio_raw)
        fin = _number(fin_raw)
        vacio = (
            inicio_raw == ""
            or fin_raw == ""
            or inicio is None
            or fin is None
        )

        if vacio:
            valido = True
            litros = 0.0
            monto = 0.0
        elif fin < inicio:
            valido = False
            litros = 0.0
            monto = 0.0
        else:
            valido = True
            litros = fin - inicio
            monto = 0.0
            if factor_valido:
                monto = litros / factor if operador == "divide" else litros * factor
            total_litros += litros
            total_monto += monto

        resultado_surtidores.append({
            "id": pump.get("id"),
            "valido": valido,
            "vacio": vacio,
            "litros": litros,
            "monto": monto,
        })

    return {
        "factor_valido": factor_valido,
        "total_litros": total_litros,
        "total_monto": total_monto,
        "surtidores": resultado_surtidores,
    }
