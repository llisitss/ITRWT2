from __future__ import annotations


class Product:
    """Товар интернет-магазина, который можно купить и оценить."""

    def __init__(self, name: str, price: float) -> None:
        self._name = name
        self._price = 0.0
        self._reviews: list[Review] = []
        self.price = price

    @property
    def name(self) -> str:
        return self._name

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Product price must be greater than zero")
        self._price = value

    @property
    def reviews(self) -> list[Review]:
        return self._reviews

    def add_review(self, review: Review) -> None:
        if review not in self._reviews:
            self._reviews.append(review)

    def remove_review(self, review: Review) -> None:
        if review not in self._reviews:
            raise ValueError("Review is not attached to this product")
        self._reviews.remove(review)

    def average_rating(self) -> float:
        if not self._reviews:
            return 0.0
        return round(
            sum(review.rating for review in self._reviews) / len(self._reviews), 2
        )

    def delivery_cost(self) -> float:
        """Базовая доставка: каждый наследник считает её по-своему."""
        return 1.0

    def describe(self) -> str:
        return f"{self._name}: {self._price} + delivery {self.delivery_cost()}, rating {self.average_rating()}"


class DigitalProduct(Product):
    """Цифровой товар отличается тем, что это файл и доставка ему не нужна."""

    def __init__(self, name: str, price: float, file_size_mb: int) -> None:
        super().__init__(name, price)
        self._file_size_mb = file_size_mb

    @property
    def file_size_mb(self) -> int:
        return self._file_size_mb

    def delivery_cost(self) -> float:
        return 0.0

    def download(self) -> str:
        return (
            f"downloading {self._name} ({self._file_size_mb} MB), price {self._price}"
        )


class HeavyProduct(Product):
    """Тяжёлый товар отличается тем, что доставка считается по весу."""

    def __init__(self, name: str, price: float, weight_kg: float) -> None:
        super().__init__(name, price)
        self._weight_kg = 0.0
        self.weight_kg = weight_kg

    @property
    def weight_kg(self) -> float:
        return self._weight_kg

    @weight_kg.setter
    def weight_kg(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Product weight must be greater than zero")
        self._weight_kg = value

    def delivery_cost(self) -> float:
        return round(2.0 + self._weight_kg * 0.5, 2)


class User:
    """Покупатель интернет-магазина, который делает заказы и оставляет отзывы."""

    def __init__(self, name: str, email: str) -> None:
        self._name = name
        self._email = ""
        self._orders: list[Cart] = []
        self.email = email

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if "@" not in value:
            raise ValueError("Email must contain @")
        self._email = value

    @property
    def orders(self) -> list[Cart]:
        return self._orders

    def write_review(self, product: Product, text: str, rating: int) -> Review:
        review = Review(self, product, text, rating)
        product.add_review(review)
        return review

    def add_order(self, cart: Cart) -> int:
        self._orders.append(cart)
        return len(self._orders)


class Admin(User):
    """Администратор отличается от пользователя тем, что модерирует и удаляет отзывы."""

    def __init__(self, name: str, email: str) -> None:
        super().__init__(name, email)
        self._deleted_reviews: list[Review] = []

    def delete_review(self, product: Product, review: Review) -> int:
        product.remove_review(review)
        self._deleted_reviews.append(review)
        return len(self._deleted_reviews)

    def moderation_report(self) -> str:
        return f"admin {self.email}: deleted {len(self._deleted_reviews)} reviews"


class Review:
    """Отзыв покупателя о товаре."""

    def __init__(self, user: User, product: Product, text: str, rating: int) -> None:
        if not isinstance(user, User):
            raise TypeError("Review needs a User")
        if not isinstance(product, Product):
            raise TypeError("Review needs a Product")
        self._user = user
        self._product = product
        self._text = text
        self._rating = 0
        self.rating = rating

    @property
    def rating(self) -> int:
        return self._rating

    @rating.setter
    def rating(self, value: int) -> None:
        if value < 1 or value > 5:
            raise ValueError("Review rating must be between 1 and 5")
        self._rating = value

    @property
    def user(self) -> User:
        return self._user

    @property
    def product(self) -> Product:
        return self._product

    def is_positive(self) -> bool:
        return self._rating >= 4

    def summary(self) -> str:
        return f"{self._user.name}: {self._rating}/5 on {self._product.name} ({self._text})"


class Cart:
    """Корзина покупателя с товарами."""

    def __init__(self, user: User) -> None:
        self._user = user
        self._products: list[Product] = []
        self._promocode: str | None = None

    @property
    def user(self) -> User:
        return self._user

    @property
    def products(self) -> list[Product]:
        return self._products

    def add(self, product: Product) -> None:
        if not isinstance(product, Product):
            raise TypeError("Cart needs a Product")
        self._products.append(product)

    def remove(self, product: Product) -> None:
        if product not in self._products:
            raise ValueError("Product is not in the cart")
        self._products.remove(product)

    def use_promocode(self, code: str) -> None:
        if not code.strip():
            raise ValueError("Promocode cannot be empty")
        self._promocode = code

    def items_total(self) -> float:
        return round(sum(product.price for product in self._products), 2)

    def delivery_total(self) -> float:
        return round(sum(product.delivery_cost() for product in self._products), 2)

    def total(self) -> float:
        return round(self.items_total() + self.delivery_total(), 2)

    def __len__(self) -> int:
        return len(self._products)

    def __str__(self) -> str:
        return (
            f"cart of {self._user.name}: {len(self._products)} items, "
            f"total {self.total()} ({self._promocode or 'no promocode'})"
        )


class FeedbackForm:
    """Форма обратной связи, которую отправляют в поддержку магазина."""

    def __init__(self, user: User) -> None:
        self._user = user
        self._message = ""
        self._sent = False

    @property
    def user(self) -> User:
        return self._user

    @property
    def message(self) -> str:
        return self._message

    @message.setter
    def message(self, value: str) -> None:
        if not value.strip():
            raise ValueError("Feedback message cannot be empty")
        self._message = value

    def send(self) -> str:
        if not self._message:
            raise ValueError("Feedback message cannot be empty")
        self._sent = True
        return f"[feedback] {self._user.email}: {self._message}"

    def status(self) -> str:
        return "sent" if self._sent else "draft"


anna = User("Анна", "anna@example.com")
admin = Admin("Oleg", "oleg@example.com")
notebook = DigitalProduct("Notebook license", 40.0, 120)
bookshelf = HeavyProduct("Bookshelf", 150.0, 25)

review = anna.write_review(notebook, "good laptop", 5)
bookshelf_review = anna.write_review(bookshelf, "too heavy", 3)
admin.delete_review(bookshelf, bookshelf_review)
print(review.summary(), review.is_positive())
print(bookshelf.reviews, admin.moderation_report())

cart = Cart(anna)
cart.add(notebook)
cart.add(bookshelf)
cart.use_promocode("SPRING")
print(len(cart), cart, cart.total())

for product in (notebook, bookshelf):
    print(product.delivery_cost())

try:
    cart.add("not a product")
except TypeError as error:
    print(error)
try:
    anna.write_review(notebook, "spam", 6)
except ValueError as error:
    print(error)

form = FeedbackForm(anna)
print(form.status())
form.message = "delivery was late"
print(form.send())
print(anna.add_order(cart))
