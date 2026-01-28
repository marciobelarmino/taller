import unittest
import io
from contextlib import redirect_stdout

from mini_venmo import MiniVenmo, Payment, UsernameException

class TestUser(unittest.TestCase):
    def setUp(self):
        self.venmo = MiniVenmo()

    # Q1: MiniVenmo.create_user creates a user with initial balance and credit card
    def test_q1_create_user_sets_balance_and_card(self):
        user = self.venmo.create_user("Bobby", 5.00, "4111111111111111")
        self.assertEqual(user.username, "Bobby")
        self.assertAlmostEqual(user.balance, 5.00)
        self.assertEqual(user.credit_card_number, "4111111111111111")

    # Q2: User.pay uses balance when enough
    def test_q2_pay_uses_balance_when_enough(self):
        payer = self.venmo.create_user("Bobby", 5.00, "4111111111111111")
        payee = self.venmo.create_user("Carol", 10.00, "4242424242424242")

        payment = payer.pay(payee, 5.00, "Coffee")

        self.assertIsInstance(payment, Payment)
        self.assertAlmostEqual(payer.balance, 0.00)
        self.assertAlmostEqual(payee.balance, 15.00)

    # Q2: User.pay uses credit card when balance is insufficient
    def test_q2_pay_uses_card_when_balance_insufficient(self):
        receiver = self.venmo.create_user("Bobby", 5.00, "4111111111111111")
        payer = self.venmo.create_user("Carol", 10.00, "4242424242424242")

        payment = payer.pay(receiver, 15.00, "Lunch")

        self.assertIsInstance(payment, Payment)
        self.assertAlmostEqual(payer.balance, 10.00)  # unchanged (paid by card)
        self.assertAlmostEqual(receiver.balance, 20.00)

    # Q3: Feed renders payments in the expected order and format
    def test_q3_feed_renders_payments(self):
        bobby = self.venmo.create_user("Bobby", 5.00, "4111111111111111")
        carol = self.venmo.create_user("Carol", 10.00, "4242424242424242")

        bobby.pay(carol, 5.00, "Coffee")
        carol.pay(bobby, 15.00, "Lunch")

        feed = bobby.retrieve_feed()

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.venmo.render_feed(feed)
        lines = buf.getvalue().strip().splitlines()

        self.assertEqual(lines[0], "Bobby paid Carol $5.00 for Coffee")
        self.assertEqual(lines[1], "Carol paid Bobby $15.00 for Lunch")

    # Q4: Adding a friend is mutual
    def test_q4_add_friend_adds_mutually(self):
        bobby = self.venmo.create_user("Bobby", 0.0, "4111111111111111")
        carol = self.venmo.create_user("Carol", 0.0, "4242424242424242")

        bobby.add_friend(carol)

        self.assertIn(carol, bobby.friends)
        self.assertIn(bobby, carol.friends)

    # Q5: Feed renders friendship events too
    def test_q5_feed_renders_friendship_event(self):
        bobby = self.venmo.create_user("Bobby", 0.0, "4111111111111111")
        carol = self.venmo.create_user("Carol", 0.0, "4242424242424242")

        bobby.add_friend(carol)

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.venmo.render_feed(bobby.retrieve_feed())
        lines = buf.getvalue().strip().splitlines()

        self.assertIn("Bobby and Carol are now friends", lines)

    def test_this_works(self):
        with self.assertRaises(UsernameException):
            raise UsernameException()