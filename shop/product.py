from abc import ABC, abstractmethod


class Product(ABC):
    """Товар интернет-магазина, который можно купить и оценить."""

    def __init__(self, name, price):
        self._name = name
        self._price = 0
        self._reviews = []
        self.price = price

    @property
    def name(self):
        return self._name

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value <= 0:
            raise ValueError("Product price must be greater than zero")
        self._price = value

    @property
    def reviews(self):
        return self._reviews

    def add_review(self, review):
        if review not in self._reviews:
            self._reviews.append(review)

    def remove_review(self, review):
        if review not in self._reviews:
            raise ValueError("Review is not attached to this product")
        self._reviews.remove(review)

    def average_rating(self):
        if not self._reviews:
            return 0.0
        return round(
            sum(review.rating for review in self._reviews) / len(self._reviews), 2
        )

    @abstractmethod
    def delivery_cost(self):
        """Стоимость доставки: каждый товар считает её по-своему."""

    def describe(self):
        return f"{self._name}: {self._price} + delivery {self.delivery_cost()}, rating {self.average_rating()}"


class DigitalProduct(Product):
    """Цифровой товар отличается тем, что это файл и доставка ему не нужна."""

    def __init__(self, name, price, file_size_mb):
        super().__init__(name, price)
        self._file_size_mb = file_size_mb

    @property
    def file_size_mb(self):
        return self._file_size_mb

    def delivery_cost(self):
        return 0.0

    def download(self):
        return (
            f"downloading {self._name} ({self._file_size_mb} MB), price {self._price}"
        )


class HeavyProduct(Product):
    """Тяжёлый товар отличается тем, что доставка считается по весу."""

    def __init__(self, name, price, weight_kg):
        super().__init__(name, price)
        self._weight_kg = 0
        self.weight_kg = weight_kg

    @property
    def weight_kg(self):
        return self._weight_kg

    @weight_kg.setter
    def weight_kg(self, value):
        if value <= 0:
            raise ValueError("Product weight must be greater than zero")
        self._weight_kg = value

    def delivery_cost(self):
        return round(2.0 + self._weight_kg * 0.5, 2)
