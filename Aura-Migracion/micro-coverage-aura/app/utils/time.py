# import calendar
# from datetime import date

# def month_seconds() -> int:
# apartir del dia actual calcula la cantidad de segundos que hay en lo que resta del mes
#     current = date.today()
#     dias = calendar.monthrange(current.year, current.month)[1]
#     return dias * 24 * 3600


def day_seconds() -> int:
    return 24 * 3600  # 86 400 segundos
