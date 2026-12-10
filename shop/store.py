"""Cestia: the online shop. This is the production code that you instrument.

Each method is a request from the app (iOS, Android or web) to the server.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from company.provider import PaymentProvider, ProviderError
from shop import observability
from shop.catalog import CATALOG, COUPONS, Product

CENT = Decimal("0.01")


@dataclass
class Customer:
    id: str
    name: str
    email: str
    device: str  # "ios", "android" or "web"
    app_version: str
    card_number: str


@dataclass
class Line:
    product: Product
    quantity: int


@dataclass
class Cart:
    lines: list[Line] = field(default_factory=list)
    discount: Decimal = Decimal("0")

    @property
    def subtotal(self) -> Decimal:
        return sum((line.product.price * line.quantity for line in self.lines), Decimal("0"))

    @property
    def total(self) -> Decimal:
        return max(self.subtotal - self.discount, Decimal("0")).quantize(CENT)

    @property
    def items(self) -> int:
        return sum(line.quantity for line in self.lines)


@dataclass
class Order:
    id: int
    customer_id: str
    amount: Decimal
    method: str


class PaymentFailed(Exception):
    pass


def context(customer: Customer) -> dict:
    """The properties that all the events must have (see TRACKING_PLAN.md)."""
    return {"device": customer.device, "app_version": customer.app_version}


class Shop:
    def __init__(self, provider: PaymentProvider | None = None):
        self.provider = provider or PaymentProvider()
        self.carts: dict[str, Cart] = {}
        self.orders: list[Order] = []

    def open_app(self, customer: Customer) -> None:
        self.carts.setdefault(customer.id, Cart())
        observability.track("app_opened", customer.id, context(customer))

    def view_product(self, customer: Customer, product_id: str) -> Product:
        return CATALOG[product_id]

    def add_to_cart(self, customer: Customer, product_id: str, quantity: int = 1) -> Cart:
        cart = self._cart(customer)
        product = CATALOG[product_id]
        for line in cart.lines:
            if line.product.id == product_id:
                line.quantity += quantity
                break
        else:
            cart.lines.append(Line(product, quantity))
        return cart

    def start_checkout(self, customer: Customer) -> Cart:
        cart = self._cart(customer)
        if not cart.lines:
            raise ValueError("The cart is empty.")
        return cart

    def apply_coupon(self, customer: Customer, code: str) -> Decimal | None:
        """Give the discount, or None if the coupon is not valid."""
        cart = self._cart(customer)
        try:
            coupon = COUPONS[code]
            cart.discount = (cart.subtotal * coupon.percent / 100).quantize(CENT)
            return cart.discount
        except Exception:
            return None

    def pay(self, customer: Customer, method: str, card_number: str | None = None) -> Order:
        cart = self._cart(customer)
        try:
            self.provider.charge(customer.id, cart.total, method, card_number)
        except ProviderError as error:
            raise PaymentFailed(error.reason) from error
        order = Order(len(self.orders) + 1, customer.id, cart.total, method)
        self.orders.append(order)
        self.carts[customer.id] = Cart()
        return order

    def _cart(self, customer: Customer) -> Cart:
        return self.carts.setdefault(customer.id, Cart())
