# Tracking plan · Cestia

The product team and the data team agree on this plan. Send **these events**, with **these names** and **these properties**. Do not send other events.

## Properties of all the events

| Property | Type | Example |
|---|---|---|
| `device` | text | `"android"` |
| `app_version` | text | `"android-3.2.0"` |

The user of each event is the `id` of the customer (example: `"u0042"`). The function `context(customer)` in `shop/store.py` gives the two properties.

## Events

| Event | When | Properties |
|---|---|---|
| `app_opened` | the customer opens the app | — |
| `product_viewed` | the customer looks at a product | `product_id` (text), `category` (text), `price` (number) |
| `product_added` | the customer adds a product to the cart | `product_id` (text), `quantity` (number), `cart_value` (number: subtotal of the cart after the change) |
| `checkout_started` | the customer starts the payment | `cart_value` (number: subtotal), `items` (number: sum of the quantities) |
| `coupon_applied` | the coupon is valid | `code` (text, as in the catalog), `discount` (number) |
| `coupon_rejected` | the coupon is not valid | `code` (text, as the customer wrote it) |
| `payment_succeeded` | the payment is correct | `method` (text), `amount` (number: total after the discount) |
| `payment_failed` | the payment provider gives an error | `method` (text), `reason` (text, from the provider) |

## Rules

- **Numbers are numbers.** The shop uses `Decimal` for money. A `Decimal` is not JSON: change it to `float` before you send it.
- **No personal data.** Do not send names, emails or card numbers. The `id` of the customer is sufficient.
- **The shop does not stop because of observability.** If the service is down, the customer can buy.
