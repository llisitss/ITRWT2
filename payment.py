from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    """Способ оплаты заказа в магазине."""

    def __init__(self, name):
        self._name = name

    @property
    def name(self):
        return self._name

    @abstractmethod
    def pay(self, amount):
        """Оплатить сумму amount; каждая реализация делает это по-своему."""

    def describe(self):
        print(f"payment method: {self._name}")


class CardPayment(PaymentMethod):
    """Оплата картой отличается тем, что проходит через эквайринг с комиссией."""

    def __init__(self, card_number, commission=0.03):
        super().__init__("card")
        self._card_number = card_number
        self._commission = commission

    @property
    def card_number(self):
        return self._card_number

    @property
    def commission(self):
        return self._commission

    def pay(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero")
        return round(amount + amount * self._commission, 2)


class CashPayment(PaymentMethod):
    """Наличная оплата отличается тем, что денег перечисляется и комиссии нет."""

    def __init__(self, cashier):
        super().__init__("cash")
        self._cashier = cashier

    @property
    def cashier(self):
        return self._cashier

    def pay(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero")
        return amount


if __name__ == "__main__":
    try:
        PaymentMethod()
    except TypeError as error:
        print(error)

    card = CardPayment("4276 1234 5678 9000")
    cash = CashPayment("kassa 3")
    card.describe()
    cash.describe()
    print(card.pay(100), cash.pay(100))

    try:

        class BrokenPayment(PaymentMethod):
            def __init__(self):
                super().__init__("broken")

        BrokenPayment()
    except TypeError as error:
        print(error)
