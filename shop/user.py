from shop.review import Review


class User:
    """Покупатель интернет-магазина, который делает заказы и оставляет отзывы."""

    def __init__(self, name, email):
        self._name = name
        self._email = ""
        self._orders = []
        self.email = email

    @property
    def name(self):
        return self._name

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if "@" not in value:
            raise ValueError("Email must contain @")
        self._email = value

    @property
    def orders(self):
        return self._orders

    def write_review(self, product, text, rating):
        review = Review(self, product, text, rating)
        product.add_review(review)
        return review

    def add_order(self, cart):
        self._orders.append(cart)
        return len(self._orders)
