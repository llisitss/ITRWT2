class BankAccount:
    """Банковский счёт с проверкой остатка при изменении."""

    def __init__(self, owner: str, balance: float = 0) -> None:
        self._owner = owner
        self._balance = 0.0
        self.balance = balance

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def balance(self) -> float:
        return self._balance

    @balance.setter
    def balance(self, value: float) -> None:
        if value < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = value

    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self.balance = self._balance + amount
        return self._balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Withdraw amount must be positive")
        if amount > self._balance:
            raise ValueError("Withdraw amount is greater than balance")
        self.balance = self._balance - amount
        return self._balance


class MathOperation:
    """Математические операции с общей константой PI."""

    PI = 3.14

    @staticmethod
    def circle_length(radius: float) -> float:
        return round(2 * radius * MathOperation.PI, 2)


class Shape:
    """Фигура, которая умеет сообщить свою площадь."""

    def area(self) -> float:
        raise NotImplementedError("Shape.area is not implemented")


class Circle(Shape):
    """Circle отличается от Shape тем, что площадь считается по одному радиусу."""

    def __init__(self, radius: float) -> None:
        self._radius = radius

    @property
    def radius(self) -> float:
        return self._radius

    def area(self) -> float:
        return round(MathOperation.PI * self._radius**2, 2)


class Rectangle(Shape):
    """Rectangle отличается от Shape тем, что площадь считается по ширине и высоте."""

    def __init__(self, width: float, height: float) -> None:
        self._width = width
        self._height = height

    @property
    def width(self) -> float:
        return self._width

    @property
    def height(self) -> float:
        return self._height

    def area(self) -> float:
        return self._width * self._height


class Book:
    """Книга с названием и автором."""

    def __init__(self, title: str, author: str) -> None:
        self._title = title
        self._author = author

    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    def describe(self) -> str:
        return f"{self._title} by {self._author}"


class Library:
    """Library хранит коллекцию объектов Book."""

    def __init__(self) -> None:
        self._books: list[Book] = []

    @property
    def books(self) -> list[Book]:
        return self._books

    def add_book(self, book: Book) -> None:
        if not isinstance(book, Book):
            raise TypeError("Library needs a Book")
        self._books.append(book)

    def find_by_author(self, author: str) -> list[Book]:
        return [book for book in self._books if book.author == author]

    def count(self) -> int:
        return len(self._books)


acc = BankAccount("Анна", 100)
print(acc.balance)
acc.deposit(50)
print(acc.balance)
try:
    acc.balance = -5
except ValueError as error:
    print(error)
try:
    acc.withdraw(500)
except ValueError as error:
    print(error)
print(acc.balance)
try:
    BankAccount("Анна", -1)
except ValueError as error:
    print(error)

for shape in (Circle(1), Rectangle(2, 5)):
    print(shape.area())
print(isinstance(Circle(1), Shape), isinstance(Rectangle(2, 5), Shape))
try:
    Shape().area()
except NotImplementedError as error:
    print(error)

library_a = Library()
library_b = Library()
book = Book("Основы Python", "Олег")
library_a.add_book(book)
library_a.add_book(Book("Чистый код", "Роберт Мартин"))
print(library_a.count(), library_b.count())
print(library_b.find_by_author("Олег"))
try:
    library_a.add_book("not a book")
except TypeError as error:
    print(error)
