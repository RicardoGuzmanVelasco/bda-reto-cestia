# Cestia · "We do not see our customers"

🇪🇸 [Versión en castellano](LEEME.md)

It is Monday morning. You are the new **data engineer** at **Cestia**. Cestia is an online grocery shop (apps for iOS and Android, and a web). Last week, the number of orders went down. The management team gives you this message:

> "I do not know what our customers do in the app. I see the orders, but I do not see the customers who do not buy. I want to see the full path, today."

The shop has **no observability**: no events, no metrics, and the errors are lost. Today you connect the shop to a real observability service. Then you use the data to find **why the customers leave**, you repair the cause, and you show that the repair works.

⏱ **Time:** 80–100 min · 👤 alone or in pairs · 🐍 Python

---

## 0 · Start and draw (10 min)

1. Click **Use this template → Create a new repository** (private). You can also make a fork.
2. In your copy, click **Code → Codespaces → Create codespace**. Wait 1–2 minutes.
3. In the terminal, run:

   ```bash
   make draw
   ```

   The draw gives you **one observability service**. The result depends on your GitHub user: if you run it again, you get the same service. Your classmates get other services. At the end, you compare them.

   On your computer (not in Codespaces), run `make draw USER=your-github-login`. In pairs, use the login of one person.

4. Open the web page of your service and make an account with the **free plan**. You do not need a credit card. If the service lets you choose the region of the data, choose **EU**.

**The services of the draw**

| Service | Type | From Python | Free alerts |
|---|---|---|---|
| [PostHog](https://posthog.com) | product analytics | package `posthog` | ✅ |
| [Umami](https://umami.is) | web analytics (open source) | HTTP API, with `requests` | ❌ |
| [Mixpanel](https://mixpanel.com) | product analytics | package `mixpanel` | ❌ |
| [Amplitude](https://amplitude.com) | product analytics | package `amplitude-analytics` | ✅ |
| [Better Stack](https://betterstack.com/telemetry) | logs | package `logtail-python` | ❌ |
| [Axiom](https://axiom.co) | logs and events | package `axiom-py` | ✅ |
| [Honeycomb](https://www.honeycomb.io) | events and traces | HTTP API, with `requests` | ✅ |

**The code**

| Folder | What it is | Can you change it? |
|---|---|---|
| `shop/` | The shop: the production code of Cestia | **yes**: this is your work |
| `company/` | The customers, the payment provider, the draw | no |
| `tests/` | The tests | no |

- `make check` runs all the tests. `make challenge N=2` runs only the tests of challenge 2.
- **The tests tell you when you are done.** The tests do not connect to your service: they use a recorder in its place.
- Some tests ask for a **screenshot** in `evidence/`. The screenshot shows that your data is in your service.

---

## Challenge 1 · Connect the shop to your service (20 min)

Write `shop/observability.py`. The shop calls only these functions, and it does not know which service you use:

- `track(event, user_id, properties)` sends one event.
- `capture_error(error, user_id, properties)` sends one exception.
- `flush()` makes sure that all the events are sent.

Also:

1. Write the name of your service in `SERVICE`.
2. Add the library of your service to `requirements.txt` and install it.
3. Copy `.env.example` to `.env` and write your key in `.env`. **Never write a key in the code**: the repository goes to GitHub.
4. Run `make ping`. Find the event `ping` and the test error in your service. Take a screenshot: `evidence/1-ping.png`.

Tests: `make challenge N=1`

<details><summary>Hint</summary>

The test disconnects the network and calls `track`. If your service is down, the customer must buy without problems. Some libraries send the events in the background. Other libraries do not: then the error is your responsibility. Look for `timeout` in the documentation.
</details>

---

## Challenge 2 · The tracking plan (20 min)

Read `TRACKING_PLAN.md`. Add the events to `shop/store.py`, with the correct names and properties. `app_opened` is already done: use it as an example.

Before you send a value, think: **is it personal data?** Is it JSON?

Tests: `make challenge N=2`

---

## Challenge 3 · One day of customers (15 min)

Run:

```bash
make traffic
```

200 customers use the shop. With some services, this can take some minutes.

In your service, make a **dashboard** that answers these questions:

1. How many customers open the app, look at a product, add a product, start the payment and pay? (A funnel.)
2. Which payment method fails most frequently? Why does it fail?

Write the answers in `answers.json` (`worst_payment_method` and `worst_payment_reason`). Take a screenshot of the dashboard: `evidence/3-dashboard.png`.

Tests: `make challenge N=3`

<details><summary>Hint</summary>

Do not count only the failures. Compare the failures with the payments of the same method.
</details>

---

## Challenge 4 · The errors that nobody sees (15 min)

In your dashboard, look at the coupons. Some customers write a coupon, the shop says "not valid", and then they leave. Is this the decision of the customer, or is it an error?

Look at `apply_coupon` in `shop/store.py`. When an exception occurs, the shop does not tell anybody. Send the exception with `capture_error`. The customer must see the same result as before ("not valid"), but now **you** see the cause.

Run `make traffic` again. In your service, find:

- the **type** of the exception (`coupon_exception`, example: `ValueError`),
- the **device** that has the problem (`coupon_problem_device`).

Write them in `answers.json`. Take a screenshot of the error: `evidence/4-error.png`.

Tests: `make challenge N=4`

---

## Challenge 5 · Repair it, and show that it works (15 min)

Repair `apply_coupon`:

- The coupons from that device must work.
- A coupon that does not exist is **not an error**: it is a normal case. Send `coupon_rejected`, but do not send an error.

Run `make traffic` again. Make a screenshot that compares the coupons **before and after** the repair: `evidence/5-after.png`.

Tests: `make challenge N=5`

---

## Challenge 6 · An alert for the bad day (15 min)

Nobody looks at the dashboard at 3 a.m. An alert looks at the data for you, and it tells a person when something is wrong.

⚠️ **Not all the services have alerts in the free plan.** `make draw` tells you if your service has them.

**If your service has alerts in the free plan:**

1. In your service, make an alert that tells you when **the payments fail too much**. You choose the condition, the threshold and the time window.
2. Run `make traffic`. The alert must **not** start: this is a normal day.
3. Run `make incident`. Bizum is down, and all the Bizum payments fail. The alert must start. Take a screenshot of the alert that you received: `evidence/6-alert.png`.
4. Complete `ALERTS.md` with `Status: done`.

**If your service does not have alerts in the free plan:**

1. Read the documentation and the prices of your service. Find the cheapest plan with alerts, and how you make this alert in that plan. Write it in `ALERTS.md`.
2. Then you have two options:
   - Skip the alert: `Status: skipped`.
   - Do the extra challenge first. Your second service always has alerts in the free plan. Then come back, do the steps above with the second service, and write `Status: done with my second service`.

Tests: `make challenge N=6`

<details><summary>Hint</summary>

On a normal day, some payments also fail. If the alert starts each day, the team stops reading it. Look at your data of a normal day before you choose the threshold. A ratio (failures / payments) is frequently better than a count: why?
</details>

---

## Extra challenge · Change of provider (30 min)

It is Friday. The management team sends a message:

> "The legal team and the finance team made a decision: next month we change the observability service. Next year, maybe we change again. I do not want to rewrite the shop each time."

Run:

```bash
make draw-second
```

You get a **second service**, different from the first. The second service always has alerts in the free plan (challenge 6). Make an account (free plan, EU region).

Now the shop calls the functions of a module, and the module calls your first service. This is not sufficient. Change the design, with object-oriented programming:

1. **The abstraction.** In `shop/observability.py`, write the abstract class `Observability` (use `ABC` and `@abstractmethod`). It has three abstract methods: `track`, `capture_error` and `flush`.
2. **One adapter for each service.** Move the code of your first service to a subclass. Then write a subclass for the second service. Each subclass has a class attribute `service` with the name of its service (example: `service = "PostHog"`). All the code of a service stays in its subclass.
3. **The factory.** Write `create(service=None) -> Observability`. It gives the object of the service. Without an argument, it reads the environment variable `OBSERVABILITY_SERVICE`. If this variable does not exist, it uses `SERVICE`. If the service does not exist, it raises an exception.
4. **The shop receives the object.** Change the shop to `Shop(provider=None, observability=None)`. The shop keeps the object in `self.observability` and sends all the events to it. Without an argument, the shop uses `create()`. The shop must not know which service it uses.

When you are done, the change of provider is **one line in `.env`**:

```bash
OBSERVABILITY_SERVICE=<your second service>
```

Run `make ping` and `make traffic` again. Find the data in the second service. Take a screenshot: `evidence/7-second.png`.

Tests: `make challenge N=7`

Questions for the close:

- Which files did you change to add the second service? Which files did you not change?
- The tests give the shop a recorder that is not a subclass of `Observability`. Why does the shop work with it?
- During a migration, you can send the data to the two services at the same time, for some weeks. How do you do it with your design, without a change to the shop?

<details><summary>Hint 1: the design</summary>

```
Shop ───────────────▶ Observability (abstract)
                         ▲            ▲
                         │            │
               FirstServiceAdapter   SecondServiceAdapter
                         │            │
                    library or API of each service
```

The shop depends on the abstraction, not on the services (*dependency inversion*). Each subclass changes the API of one service into the API of the shop (*adapter*). To add a service, you add a class: you do not change the shop (*open/closed*).
</details>

<details><summary>Hint 2: an example with a service that writes to the terminal</summary>

This example is not one of the services of the draw. It writes the events in the terminal. Use it as a model for your two adapters.

```python
# shop/observability.py
from __future__ import annotations

import os
from abc import ABC, abstractmethod

from dotenv import load_dotenv

load_dotenv()

SERVICE = "..."  # your first service, as before


class Observability(ABC):
    service: str

    @abstractmethod
    def track(self, event: str, user_id: str, properties: dict) -> None: ...

    @abstractmethod
    def capture_error(self, error: Exception, user_id: str, properties: dict) -> None: ...

    @abstractmethod
    def flush(self) -> None: ...


class ConsoleObservability(Observability):
    service = "Console"

    def track(self, event, user_id, properties):
        print(f"[event] {user_id} {event} {properties}")

    def capture_error(self, error, user_id, properties):
        print(f"[error] {user_id} {type(error).__name__}: {error} {properties}")

    def flush(self):
        pass


ADAPTERS = {cls.service: cls for cls in [ConsoleObservability]}  # add your two classes


def create(service: str | None = None) -> Observability:
    name = service or os.environ.get("OBSERVABILITY_SERVICE") or SERVICE
    if name not in ADAPTERS:
        raise ValueError(f"Unknown observability service: {name}")
    return ADAPTERS[name]()
```

```python
# shop/store.py
class Shop:
    def __init__(self, provider=None, observability=None):
        self.provider = provider or PaymentProvider()
        self.observability = observability or create()

    def open_app(self, customer):
        self.carts.setdefault(customer.id, Cart())
        self.observability.track("app_opened", customer.id, context(customer))
```

Then try it: `OBSERVABILITY_SERVICE=Console make ping`.
</details>

---

## Close (10 min, as a group)

1. Which problem can you see with the events, but not with the table of orders?
2. Compare your service with the service of a classmate who has a different type (product analytics, logs, events). What was easy? What was difficult? Which service do you recommend for Cestia, and why?
3. Which data do you send to another company? In which country is it stored? Do the customers need to give their consent?
4. What occurs if your service is down? What occurs if you send one million events each day?
