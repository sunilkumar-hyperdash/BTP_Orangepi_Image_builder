def format_number_for_presentation(value: float, fixed_precision: int = None) -> str:
    if fixed_precision is not None:
        format_string = '{:.' + fixed_precision.__str__() + 'f}'
        return format_string.format(value)
    if 0 <= round(abs(value), 3) < 0.01:
        return '{:.3f}'.format(value)
    elif 0.01 <= round(abs(value), 2) < 10:
        return '{:.2f}'.format(value)
    elif 10 <= round(abs(value), 1) < 100:
        return '{:.1f}'.format(value)
    else:
        return int(round(value, 0)).__str__()
