import math


def _number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    return number if math.isfinite(number) and number >= 0 else 0.0


def calcular_cierre(data):
    tasa_input = _number(data.get("tasa"))
    tasa = tasa_input if tasa_input > 0 else 1.0

    pos_bs = sum(
        _number(data.get(key))
        for key in ("pos_credito", "pos_debito", "pos_mastercard")
    )
    pago_movil_bs = _number(data.get("pago_movil"))
    efectivo_items = data.get("efectivo_bs", [])
    if not isinstance(efectivo_items, list):
        raise ValueError("efectivo_bs debe ser una lista de montos.")
    efectivo_bs = sum(_number(value) for value in efectivo_items)
    otros_usd = _number(data.get("otros_usd"))
    divisas_usd = _number(data.get("divisas_usd"))
    surtido_usd = _number(data.get("surtido_usd"))

    pos_usd = pos_bs / tasa
    pago_movil_usd = pago_movil_bs / tasa
    efectivo_usd = efectivo_bs / tasa
    total_bs_usd = pos_usd + pago_movil_usd + efectivo_usd
    total_pagado_usd = total_bs_usd + otros_usd + divisas_usd

    return {
        "tasa": tasa,
        "pos_bs": pos_bs,
        "pos_usd": pos_usd,
        "pago_movil_bs": pago_movil_bs,
        "pago_movil_usd": pago_movil_usd,
        "efectivo_bs": efectivo_bs,
        "efectivo_usd": efectivo_usd,
        "otros_usd": otros_usd,
        "divisas_usd": divisas_usd,
        "total_bs_usd": total_bs_usd,
        "total_pagado_usd": total_pagado_usd,
        "surtido_usd": surtido_usd,
        "variacion": total_pagado_usd - surtido_usd,
    }
