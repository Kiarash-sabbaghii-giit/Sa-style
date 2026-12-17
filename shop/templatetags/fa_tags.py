from django import template

register = template.Library()

PERSIAN_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


@register.filter(name='fa_digits')
def fa_digits(value):
    if value is None:
        return ''
    return str(value).translate(PERSIAN_DIGITS)


@register.filter(name='fa_price')
def fa_price(value):
    try:
        n = int(float(value))
        return f'{n:,}'.translate(PERSIAN_DIGITS)
    except (TypeError, ValueError):
        return value
