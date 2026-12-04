Draft — sending it without the human's approval is forbidden

Duplicate-check result (run before writing): **new lead, not an existing customer** — email 619017@example.com is not in company/customers.csv (checked 1800 customer rows).
Source: company/customers.csv

---

## The message (≤ 120 words)

Mr. Hany Lotfy, greetings.

I am on the business development team at Atlas Home. Our file shows "Premium Fitouts 61" is a distributor in Assiut with status qualified for cooperation — we want to take a practical first step with you.

Our range is 401 products in 7 categories (acs · cooking · kitchen-small · personal-care · refrigerators · tvs · washers), all covered by the approved US market price list valid from 2026-10-01 — details at the meeting.

The offer: a short call where we walk you through the range and the ordering process for distributors, then set up a first trial order that fits the Assiut market.

If this works for you, reply with a time that suits you and we will handle the rest.

Regards — business development team, Atlas Home

---

## Sources for the message facts

- The name "Hany Lotfy" + "Premium Fitouts 61" + distributor in Assiut + status qualified
  Source: company/partners.csv
- The range: 401 products in 7 categories (acs · cooking · kitchen-small · personal-care · refrigerators · tvs · washers)
  Source: company/products.csv
- The approved US market price list valid from 2026-10-01 (stated as general info with no numbers — any specific price mention is quoted from numbers.md with its check line)
  Source: company/prices_us.csv
- Duplicate check: new lead — the email is absent from 1800 rows (an absence has no check line; the count lives in calc_numbers.py)
  Source: company/customers.csv

Notes for the reviewer:
- No purchase price, no price number, no discount or appointment promise in the message text.
- One call to action: "reply with a time".
- No send trace of any kind — the file is a draft for reading only.
