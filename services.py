from sqlite3 import IntegrityError
from decimal import Decimal, InvalidOperation
import dto

import database


class NotFoundException(Exception):
    pass


class ConflictException(Exception):
    pass


class BadRequestException(Exception):
    pass


def get_all_currencies():
    return [
        dto.CurrencyDto(
            currency["id"], currency["name"], currency["code"], currency["sign"]
        ).to_dict()
        for currency in database.get_db()
    ]


def get_currency(code):
    currency = database.get_currency_by_code(code)
    if currency:
        return dto.CurrencyDto(
            currency["id"], currency["name"], currency["code"], currency["sign"]
        ).to_dict()
    else:
        raise NotFoundException("Валюта не найдена")


def get_exchange_rate(base_currency_code, target_currency_code):
    rate = database.get_exchange_rate_by_code(base_currency_code, target_currency_code)
    if rate:
        return rate
    else:
        raise NotFoundException("Обменный курс для пары не найден")


def get_all_exchange_rates():
    return database.get_exchange_rates()


def format_exchange_rate(rate_data):
    base_currency = dto.CurrencyDto(
        id=rate_data["base_id"],
        name=rate_data["base_name"],
        code=rate_data["base_code"],
        sign=rate_data["base_sign"],
    )
    target_currency = dto.CurrencyDto(
        id=rate_data["target_id"],
        name=rate_data["target_name"],
        code=rate_data["target_code"],
        sign=rate_data["target_sign"],
    )
    return dto.ExchangeRateDto(
        id=rate_data["id"],
        base_currency_dto=base_currency,
        target_currency_dto=target_currency,
        rate=rate_data["rate"],
    ).to_dict()


def create_exchange_rate(base_currency_code, target_currency_code, rate):
    try:
        exchange_rates_id = database.post_exchange_rate_to_db(
            base_currency_code, target_currency_code, rate
        )
        if exchange_rates_id:
            rates = database.get_exchange_rate_by_code(
                base_currency_code, target_currency_code
            )
            return format_exchange_rate(rates)
        else:
            raise NotFoundException(
                "Одна (или обе) валюта из валютной пары не существует в БД"
            )
    except IntegrityError:
        raise ConflictException("Валютная пара с таким кодом уже существует")


def update_exchange_rate_by_codes(base_code, target_code, rate):
    if database.update_exchange_rate(base_code, target_code, rate):
        return format_exchange_rate(
            database.get_exchange_rate_by_code(base_code, target_code)
        )
    else:
        raise NotFoundException("Валютная пара отсутствует в базе данных")


def create_currency(name, code, sign):
    try:
        currency_id = database.post_currency_to_db(name, code, sign)
        return dto.CurrencyDto(currency_id, name, code, sign).to_dict()
    except IntegrityError:
        raise ConflictException("Валюта с таким кодом уже существует")


def calculate_exchange(from_code, to_code, amount):
    try:
        amount = Decimal(amount)
    except InvalidOperation:
        raise BadRequestException("Отсутствует нужное поле формы")

    try:
        rate_data = database.get_exchange_rate_by_code(from_code, to_code)
        if rate_data:
            base_currency = dto.CurrencyDto(
                rate_data["base_id"],
                rate_data["base_name"],
                rate_data["base_code"],
                rate_data["base_sign"],
            )
            target_currency = dto.CurrencyDto(
                rate_data["target_id"],
                rate_data["target_name"],
                rate_data["target_code"],
                rate_data["target_sign"],
            )
            rate = Decimal(str(rate_data["rate"]))
            converted = amount * rate
            return dto.ExchangeResponseDto(
                base_currency,
                target_currency,
                round(rate, 2),
                amount,
                round(converted, 2),
            ).to_dict()
        else:
            raise NotFoundException("Обменный курс для пары не найден")
    except NotFoundException:
        rate_data = database.get_exchange_rate_by_code(to_code, from_code)
        if rate_data:
            rate = Decimal(str(rate_data["rate"]))
            converted = amount / rate
            base_currency = dto.CurrencyDto(
                rate_data["target_id"],
                rate_data["target_name"],
                rate_data["target_code"],
                rate_data["target_sign"],
            )
            target_currency = dto.CurrencyDto(
                rate_data["base_id"],
                rate_data["base_name"],
                rate_data["base_code"],
                rate_data["base_sign"],
            )
            return dto.ExchangeResponseDto(
                base_currency,
                target_currency,
                round(1 / rate, 2),
                amount,
                round(converted, 2),
            ).to_dict()
        else:
            rate_from = database.get_exchange_rate_by_code(from_code, "USD")
            rate_to = database.get_exchange_rate_by_code("USD", to_code)
            if not rate_from or not rate_to:
                raise NotFoundException("Обменный курс для пары не найден")
            rate = Decimal(str(rate_from["rate"])) * Decimal(str(rate_to["rate"]))
            converted = amount * rate
            base_currency_data = database.get_currency_by_code(from_code)
            target_currency_data = database.get_currency_by_code(to_code)
            if not base_currency_data or not target_currency_data:
                raise NotFoundException("Валюта не найдена")
            base_currency = dto.CurrencyDto(
                base_currency_data["id"],
                base_currency_data["name"],
                base_currency_data["code"],
                base_currency_data["sign"],
            )
            target_currency = dto.CurrencyDto(
                target_currency_data["id"],
                target_currency_data["name"],
                target_currency_data["code"],
                target_currency_data["sign"],
            )
            return dto.ExchangeResponseDto(
                base_currency,
                target_currency,
                round(rate, 2),
                amount,
                round(converted, 2),
            ).to_dict()
