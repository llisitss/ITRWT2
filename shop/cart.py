from shop.product import Product


class Cart:
    """Корзина покупателя с товарами."""

    def __init__(self, user):
        self._user = user
        self._products = []
        self._promocode = None

    @property
    def user(self):
        return self._user

    @property
    def products(self):
        return self._products

    def add(self, product):
        if not isinstance(product, Product):
            raise TypeError("Cart needs a Product")
        self._products.append(product)

    def remove(self, product):
        if product not in self._products:
            raise ValueError("Product is not in the cart")
        self._products.remove(product)

    def use_promocode(self, code):
        if not code:
            raise ValueError("Promocode cannot be empty")
        self._promocode = code

    def items_total(self):
        return round(sum(product.price for product in self._products), 2)

    def delivery_total(self):
        return round(sum(product.delivery_cost() for product in self._products), 2)

    def grand_total(self):
        return round(self.items_total() + self.delivery_total(), 2)

    def __len__(self):
        return len(self._products)

    def __str__(self):
        return f"cart of {self._user.name}: {len(self._products)} items, total {self.grand_total()} ({self._promocode or 'no promocode'})"
