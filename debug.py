from collections import defaultdict
from decimal import Decimal
from datetime import datetime, date, timedelta
import re

DATE_FORMAT = "%Y,%m,%d"
PATTERN_DATE = re.compile(
    r"(\d{4})[,./-](\d{2})[,./-](\d{2})|(\d{2})[,./-](\d{2})[,./-](\d{4})"
)

# Используется defaultdict(list) для хранения нескольких партий одного продукта
goods = defaultdict(list)


def parsing_date(obj_math: re.Match) -> str:
    """Функция преобразует сроку в необходимый формат даты

    Функция принимает объект math и

    Args:
    items (defaultdict): Словарь.
    title (str): Название продукта
    amount (int, Decimal): количество единиц продукта
    expiration_date (date): срок годности продукта

    Returns:
    None
    """

    parsing_group = obj_math.groups()
    if parsing_group[0] is not None:
        year, month, day = parsing_group[0], parsing_group[1], parsing_group[2]
        return f"{year},{month},{day}"
    else:
        year, month, day = parsing_group[3], parsing_group[4], parsing_group[5]
        return f"{year},{month},{day}"


def add(
    items: defaultdict[str, list[dict[int | Decimal, date | None]]],
    title: str,
    amount: str,
    expiration_date: str = None,
) -> None:

    # Функция использует словарь defaultdict(list)
    """Функция добавляет сведения о закупленных продуктах

    Функция принимает словарь, название продукта,
    количество продукта, срок годности продукта.
    В случае отсутсвия наименования продукта в словаре,
    создает новый продукт, указывает количество и
    срок годности.
    В случае наличия наименования продукта в словаре
    добавляет данные новой партии продукта,
    а также сведения о количестве продукта и дате
    изготовления отнсительно партии закупки.

    Args:
    items (defaultdict): Словарь.
    title (str): Название продукта
    amount (int, Decimal): количество единиц продукта
    expiration_date (date): срок годности продукта

    Returns:
    None
    """
    items = defaultdict(list)
    if expiration_date is not None:
        parsing_string_date = PATTERN_DATE.sub(parsing_date, expiration_date)
        expiration_date = datetime.strptime(parsing_string_date, DATE_FORMAT)
        expiration_date = expiration_date.date()
    if amount.isdigit():
        amount = int(amount)
    else:
        amount = Decimal(amount)
    if not isinstance(items, defaultdict):
        raise ValueError(f"items должен быть defaultdict")
    items[title].append(
        {
            "amount": amount,
            "expiration_date": expiration_date,
        }
    )
    return items

def add_by_note(
    items: defaultdict[str, list[dict[int | Decimal, date | None]]], note: str
) -> None:
    """Функция разбивает строку с данными

    Функция принимает строку, разбивает и выделяет название продукта,
    количество продукта, срок годности продукта.
    Вызывает функцию add() и передает полученные данные в качестве
    аргументов

    Args:
    items (defaultdict): Словарь.
    note (str) строка содержащая данные о партии продукта

    Returns:
    None
    """
    split_notes = note.split(" ")
    expiration_date = PATTERN_DATE.sub(parsing_date, split_notes[-1])
    amount = split_notes[-2]
    title = " ".join(split_notes[:-2])
    add(items, title, amount, expiration_date)


def find(
    items: defaultdict[str, list[dict[int | Decimal, date | None]]], needle: str
) -> list[str, ...]:
    """Функция осуществляет поиск продукта по ключу needle

    Функция принимает строку и осуществляет поиск подстроки
    в ключах словаря.

    Args:
    items (defaultdict): Словарь.
    needle (str) строка для поиска подстроки

    Returns:
    list список найденных наименований продуктов
    """
    return [i for i in items if i.lower().find(needle.lower())]


def get_amount(
    items: defaultdict[str, list[dict[int | Decimal, date | None]]], needle: str
) -> Decimal:
    """Функция осуществляет подсчет суммы искомого продукта

    Функция принимает строку и осуществляет поиск подстроки
    в ключах словаря. При совпадении суммирует количество продукта

    Args:
    items (defaultdict): Словарь.
    needle (str) строка для поиска подстроки

    Returns:
    product_amount количество продуктов
    """
    product_amount = Decimal()
    for i in find(items, needle):
        product_amount += sum(i["amount"] for i in items[i])
    return product_amount


def get_expired(
    items: defaultdict[str, list[dict[int | Decimal, date | None]]],
    in_advance_days: int = 0,
) -> List[tuple(str, Decimal)]:
    """Функция осуществляет поиск продуктов с истекшим сроком годности

    Функция принимает количество дней, прибавляет к текущей дате,
    осуществляет поиск продуктов срок годности которых истекает
    с учётом условий переданных аргументов

    Args:
    items (defaultdict): Словарь.
    in_advance_days (int) количество дней

    Returns:
    result (list(tuple(str, decimal))) cписок кортежей
    (Название продукта, количество)
    """
    period_warrenty = timedelta(days=in_advance_days)
    result = []
    today = date.today() + period_warrenty
    amount = Decimal()

    for i in items:
        for j in items[i]:
            if j["expiration_date"] >= today:
                amount += j["amount"]
        if amount > 0:
            result.append((i, amount))
            amount = 0
    return result


print(add({}, "яйца фабрики", "15", "2026-08-25"))