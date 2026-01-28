import re
import uuid


class UsernameException(Exception):
    pass


class PaymentException(Exception):
    pass


class CreditCardException(Exception):
    pass


class Payment:

    def __init__(self, amount, actor, target, note):
        self.id = str(uuid.uuid4())
        self.amount = float(amount)
        self.actor = actor
        self.target = target
        self.note = note


class User:

    def __init__(self, username):
        self.credit_card_number = None
        self.balance = 0.0
        self.friends = set()
        self._feed = []

        if self._is_valid_username(username):
            self.username = username
        else:
            raise UsernameException('Username not valid.')

    def retrieve_feed(self):
        return list(self._feed)

    def retrieve_activity(self):
        return self.retrieve_feed()

    def add_friend(self, new_friend):
        if not isinstance(new_friend, User):
            raise TypeError("Friend must be a User.")
        if new_friend is self:
            raise ValueError("User cannot friend themselves.")

        if new_friend not in self.friends:
            self.friends.add(new_friend)
            new_friend.friends.add(self)

            event = ("friend", self, new_friend)
            self._feed.append(event)
            new_friend._feed.append(event)

    def add_to_balance(self, amount):
        self.balance += float(amount)

    def add_credit_card(self, credit_card_number):
        if self.credit_card_number is not None:
            raise CreditCardException('Only one credit card per user!')

        if self._is_valid_credit_card(credit_card_number):
            self.credit_card_number = credit_card_number
        else:
            raise CreditCardException('Invalid credit card number.')

    def pay(self, target, amount, note):
        amount = float(amount)
        if self.balance >= amount:
            return self.pay_with_balance(target, amount, note)
        return self.pay_with_card(target, amount, note)

    def pay_with_card(self, target, amount, note):
        amount = float(amount)

        if self.username == target.username:
            raise PaymentException('User cannot pay themselves.')

        elif amount <= 0.0:
            raise PaymentException('Amount must be a non-negative number.')

        elif self.credit_card_number is None:
            raise PaymentException('Must have a credit card to make a payment.')

        self._charge_credit_card(self.credit_card_number)
        payment = Payment(amount, self, target, note)
        target.add_to_balance(amount)

        event = ("payment", payment)
        self._feed.append(event)
        target._feed.append(event)

        return payment

    def pay_with_balance(self, target, amount, note):
        amount = float(amount)

        if self.username == target.username:
            raise PaymentException('User cannot pay themselves.')
        if amount <= 0.0:
            raise PaymentException('Amount must be a non-negative number.')
        if self.balance < amount:
            raise PaymentException('Insufficient balance.')

        self.balance -= amount
        payment = Payment(amount, self, target, note)
        target.add_to_balance(amount)

        event = ("payment", payment)
        self._feed.append(event)
        target._feed.append(event)

        return payment

    def _is_valid_credit_card(self, credit_card_number):
        return credit_card_number in ["4111111111111111", "4242424242424242"]

    def _is_valid_username(self, username):
        return re.match('^[A-Za-z0-9_\\-]{4,15}$', username)

    def _charge_credit_card(self, credit_card_number):
        # magic method that charges a credit card thru the card processor
        pass


class MiniVenmo:
    def create_user(self, username, balance, credit_card_number):
        user = User(username)
        user.add_to_balance(balance)
        if credit_card_number is not None:
            user.add_credit_card(credit_card_number)
        return user

    def render_feed(self, feed):
        # Bobby paid Carol $5.00 for Coffee
        # Carol paid Bobby $15.00 for Lunch
        for event in feed:
            kind = event[0]
            if kind == "payment":
                payment = event[1]
                print(f"{payment.actor.username} paid {payment.target.username} "
                      f"${payment.amount:.2f} for {payment.note}")
            elif kind == "friend":
                u1, u2 = event[1], event[2]
                print(f"{u1.username} and {u2.username} are now friends")

    @classmethod
    def run(cls):
        venmo = cls()

        bobby = venmo.create_user("Bobby", 5.00, "4111111111111111")
        carol = venmo.create_user("Carol", 10.00, "4242424242424242")

        try:
            # should complete using balance
            bobby.pay(carol, 5.00, "Coffee")

            # should complete using card
            carol.pay(bobby, 15.00, "Lunch")
        except PaymentException as e:
            print(e)

        feed = bobby.retrieve_feed()
        venmo.render_feed(feed)

        bobby.add_friend(carol)
