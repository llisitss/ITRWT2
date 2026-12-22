from shop.user import User


class Admin(User):
    """Администратор отличается от пользователя тем, что модерирует и удаляет отзывы."""

    def __init__(self, name, email):
        super().__init__(name, email)
        self._deleted_reviews = []

    def delete_review(self, product, review):
        product.remove_review(review)
        self._deleted_reviews.append(review)
        return len(self._deleted_reviews)

    def moderation_report(self):
        return f"admin {self.email}: deleted {len(self._deleted_reviews)} reviews"
