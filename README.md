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

| Service | Type | From Python |
|---|---|---|
| [PostHog](https://posthog.com) | product analytics | package `posthog` |
| [Umami](https://umami.is) | web analytics (open source) | HTTP API, with `requests` |
| [Mixpanel](https://mixpanel.com) | product analytics | package `mixpanel` |
| [Amplitude](https://amplitude.com) | product analytics | package `amplitude-analytics` |
| [Better Stack](https://betterstack.com/telemetry) | logs | package `logtail-python` |
| [Axiom](https://axiom.co) | logs and events | package `axiom-py` |
| [Honeycomb](https://www.honeycomb.io) | events and traces | HTTP API, with `requests` |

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

## Close (10 min, as a group)

1. Which problem can you see with the events, but not with the table of orders?
2. Compare your service with the service of a classmate who has a different type (product analytics, logs, events). What was easy? What was difficult? Which service do you recommend for Cestia, and why?
3. Which data do you send to another company? In which country is it stored? Do the customers need to give their consent?
4. What occurs if your service is down? What occurs if you send one million events each day?
