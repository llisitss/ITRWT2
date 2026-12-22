from shop.product import Product


class Review:
    """Отзыв покупателя о товаре."""

    def __init__(self, user, product, text, rating):
        if not (hasattr(user, "name") and hasattr(user, "email")):
            raise TypeError("Review needs a User")
        if not isinstance(product, Product):
            raise TypeError("Review needs a Product")
        self._user = user
        self._product = product
        self._text = text
        self._rating = 0
        self.rating = rating

    @property
    def rating(self):
        return self._rating

    @rating.setter
    def rating(self, value):
        if value < 1 or value > 5:
            raise ValueError("Review rating must be between 1 and 5")
        self._rating = value

    @property
    def user(self):
        return self._user

    @property
    def product(self):
        return self._product

    def is_positive(self):
        return self._rating >= 4

    def summary(self):
        return f"{self._user.name}: {self._rating}/5 on {self._product.name} ({self._text})"
