"""Единая точка запуска примеров магазина: классы импортируются из пакета shop."""

from shop import Cart, FeedbackForm, Review, User
from shop.admin import Admin as ShopAdmin
from shop.product import DigitalProduct, HeavyProduct

if __name__ == "__main__":
    try:
        from shop.product import Product as ProductBase

        ProductBase("abstract product", 10.0)
    except TypeError as error:
        print(error)

    anna = User("Анна", "anna@example.com")
    admin = ShopAdmin("Oleg", "oleg@example.com")

    notebook = DigitalProduct("Notebook license", 40.0, 120)
    bookshelf = HeavyProduct("Bookshelf", 150.0, 25)

    for product in (notebook, bookshelf):
        print(product.delivery_cost())

    print(anna.write_review(notebook, "good laptop", 5).summary())
    bookshelf_review = anna.write_review(bookshelf, "too heavy", 3)
    admin.delete_review(bookshelf, bookshelf_review)
    print(bookshelf.reviews, admin.moderation_report())

    cart_a = Cart(anna)
    cart_b = Cart(User("Ivan", "ivan@example.com"))
    cart_a.add(notebook)
    cart_b.add(bookshelf)
    cart_b.add(notebook)
    print(len(cart_a), cart_a, len(cart_b))
    print(cart_b.grand_total(), isinstance(bookshelf_review, Review))

    form = FeedbackForm(anna)
    form.message = "delivery was late"
    print(form.status(), form.send())
    print(anna.add_order(cart_a), anna.add_order(cart_b))
