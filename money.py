class Money:
    """Денежная сумма с валютой."""

    def __init__(self, amount, currency="RUB"):
        self._amount = amount
        self._currency = currency

    @property
    def amount(self):
        return self._amount

    @property
    def currency(self):
        return self._currency

    def __str__(self):
        return f"{self._amount} {self._currency}"

    def __repr__(self):
        return f"Money(amount={self._amount}, currency='{self._currency}')"

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other._amount and self._currency == other._currency

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        if self._currency != other._currency:
            raise ValueError("Cannot add money of different currencies")
        return Money(self._amount + other._amount, self._currency)


if __name__ == "__main__":
    a, b = Money(5), Money(7)
    print(str(a), repr(a))
    print(a == b, a == Money(5), Money(5, "USD") == Money(5))
    total = a + b
    print(total, a, b)

    try:
        Money(5) + Money(7, "USD")
    except ValueError as error:
        print(error)

    print(a == 5)
