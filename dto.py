class CurrencyDto:
    def __init__(self, id, name, code, sign):
        self.id = id
        self.name = name
        self.code = code
        self.sign = sign

    def to_dict(self):
        return {"id": self.id, "name": self.name, "code": self.code, "sign": self.sign}


class ExchangeRateDto:
    def __init__(self, id, base_currency_dto, target_currency_dto, rate):
        self.id = id
        self.baseCurrency = base_currency_dto
        self.targetCurrency = target_currency_dto
        self.rate = rate

    def to_dict(self):
        return {
            "id": self.id,
            "baseCurrency": self.baseCurrency.to_dict(),
            "targetCurrency": self.targetCurrency.to_dict(),
            "rate": self.rate,
        }


class ExchangeResponseDto:
    def __init__(
        self, base_currency_dto, target_currency_dto, rate, amount, converted_amount
    ):
        self.baseCurrency = base_currency_dto
        self.targetCurrency = target_currency_dto
        self.rate = float(rate)
        self.amount = float(amount)
        self.convertedAmount = float(converted_amount)

    def to_dict(self):
        return {
            "baseCurrency": self.baseCurrency.to_dict(),
            "targetCurrency": self.targetCurrency.to_dict(),
            "rate": self.rate,
            "amount": self.amount,
            "convertedAmount": self.convertedAmount,
        }
