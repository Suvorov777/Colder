from decimal import Decimal
from datetime import datetime, date, timedelta
import re

DATE_FORMAT = "%Y-%m-%d"
PATTERN_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
goods = dict()


def add(
    items: dict,
    title: str,
    amount: int | Decimal,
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
    items (dict): Словарь.
    title (str): Название продукта
    amount (int, Decimal): количество единиц продукта
    expiration_date (date): срок годности продукта

    Returns:
    None
    """
    if expiration_date is not None:
        expiration_date = datetime.strptime(expiration_date, DATE_FORMAT).date()
    if title not in items:
        items.setdefault(title, [])
        items.get(title).append(
            {
                "amount": amount,
                "expiration_date": expiration_date,
            }
        )
    else:
        items.get(title).append(
            {
                "amount": amount,
                "expiration_date": expiration_date,
            }
        )
    return items


def add_by_note(items: dict, note: str) -> None:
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
    expiration_date = PATTERN_DATE.search(split_notes[-1].strip())
    if expiration_date is not None:
        expiration_date = expiration_date.group(0)
    amount = (
        Decimal(split_notes[-2].strip())
        if expiration_date is not None
        else Decimal(split_notes[-1].strip())
    )
    title = (
        " ".join(split_notes[:-1])
        if expiration_date is None
        else " ".join(split_notes[:-2])
    )
    add(items, title, amount, expiration_date)


def find(items: dict, needle: str) -> list[str, ...]:
    """Функция осуществляет поиск продукта по ключу needle

    Функция принимает строку и осуществляет поиск подстроки
    в ключах словаря.

    Args:
    items (defaultdict): Словарь.
    needle (str) строка для поиска подстроки

    Returns:
    list список найденных наименований продуктов
    """
    return [i for i in items if needle.lower() in i.lower()]


def get_amount(items: dict, needle: str) -> Decimal:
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
        product_amount += sum(i.get("amount", 0) for i in items[i])
    return product_amount


def get_expired(
    items: dict,
    in_advance_days: int = 0,
) -> list[tuple[str, Decimal]]:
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
            if j["expiration_date"] is not None and j["expiration_date"] <= today:
                amount += j.get("amount", 0)
        if amount > 0:
            result.append((i, amount))
            amount = 0
    return result

add_by_note(goods, "пельмени русские 15 2026-03-26")
