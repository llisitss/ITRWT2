class FeedbackForm:
    """Форма обратной связи, которую отправляют в поддержку магазина."""

    def __init__(self, user):
        self._user = user
        self._message = ""
        self._sent = False

    @property
    def user(self):
        return self._user

    @property
    def message(self):
        return self._message

    @message.setter
    def message(self, value):
        if not value.strip():
            raise ValueError("Feedback message cannot be empty")
        self._message = value

    def send(self):
        if not self._message:
            raise ValueError("Feedback message cannot be empty")
        self._sent = True
        return f"[feedback] {self._user.email}: {self._message}"

    def status(self):
        return "sent" if self._sent else "draft"
