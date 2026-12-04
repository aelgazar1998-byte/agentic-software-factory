#!/usr/bin/env python3
"""check_answers — verifies that answers.json is honest: every answer is recomputed from company/ by itself.

usage: python3 tools/check_answers.py
if any number in answers.json does not match the recomputation from the data -> exit 1.
this is what keeps the "answers" from being just written words — they must come out of the files.
"""
import csv
import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from checks import company_rules as R  # noqa: E402

ROOT = R.ROOT


def main():
    with open(os.path.join(ROOT, "answers.json"), encoding="utf-8") as f:
        answers = json.load(f)["problems"]
    problems = []

    def eq(name, stated, computed):
        if abs(float(stated) - float(computed)) > 0.01:
            problems.append("%s: written %s but recompute gave %s" % (name, stated, computed))

    p = answers["old_price_on_page"]
    cur = R.keyed_rows("prices_us.csv")[p["sku"]]["price_usd"]
    if int(cur) != p["price_current_usd"]:
        problems.append("old_price: the approved price in prices_us.csv = %s not %s" % (cur, p["price_current_usd"]))
    page = open(os.path.join(R.COMPANY, p["page"]), encoding="utf-8").read()
    if str(p["price_shown_usd"]) not in page.replace(",", ""):
        problems.append("old_price: the shown price is not on the page %s" % p["page"])
    n = sum(1 for o in R.load("orders.csv")
            if o["sku"] == p["sku"] and o["date"] >= "2026-11-01" and int(o["unit_price"]) == p["price_shown_usd"])
    eq("old_price.orders_at_old_price_nov", p["orders_at_old_price_nov"], n)
    eq("old_price.price_difference_usd", p["price_difference_usd"], n * (p["price_current_usd"] - p["price_shown_usd"]))
    cost = int(next(r for r in R.load("products.csv") if r["sku"] == p["sku"])["unit_cost_usd"])
    eq("old_price.unit_cost_usd", p["unit_cost_usd"], cost)
    eq("old_price.real_loss_usd", p["real_loss_usd"], n * (cost - p["price_shown_usd"]))
    day = [o for o in R.load("orders.csv") if o["sku"] == p["sku"] and o["date"] == p["launch_day"] and int(o["unit_price"]) == p["price_shown_usd"]]
    eq("old_price.all_on_launch_day", n, len(day))

    p = answers["campaign_roas4_loses_after_returns_shipping"]
    c117 = [o for o in R.load("orders.csv") if o["campaign_id"] == p["campaign_id"]]
    rev = sum(int(o["qty"]) * int(o["unit_price"]) for o in c117)
    ret = [o for o in c117 if o["status"] == "returned"]
    refunds = sum(int(o["qty"]) * int(o["unit_price"]) for o in ret)
    ship_out = sum(int(o["shipping_fee"]) for o in c117)
    ship_back = len(ret) * (ship_out // len(c117)) if c117 else 0
    eq("campaign.orders", p["orders"], len(c117))
    eq("campaign.gross_revenue_usd", p["gross_revenue_usd"], rev)
    eq("campaign.roas_gross", p["roas_gross"], round(rev / p["spend_usd"], 2))
    eq("campaign.returned_orders", p["returned_orders"], len(ret))
    eq("campaign.refunds_usd", p["refunds_usd"], refunds)
    eq("campaign.shipping_out_usd", p["shipping_out_usd"], ship_out)
    eq("campaign.shipping_back_usd", p["shipping_back_usd"], ship_back)
    eq("campaign.net_after_returns_shipping_usd", p["net_after_returns_shipping_usd"],
       rev - refunds - ship_out - ship_back)
    eq("campaign.loss_usd", p["loss_usd"], p["spend_usd"] - (rev - refunds - ship_out - ship_back))

    p = answers["stock_shown_available_but_reserved"]
    row = R.keyed_rows("stock.csv")["%s@%s" % (p["sku"], p["warehouse"])]
    eq("stock.available_true", p["available_true"], int(row["on_hand"]) - int(row["reserved"]))
    if int(row["available"]) != p["available_shown"]:
        problems.append("stock: what is written in stock.csv is %s not %s" % (row["available"], p["available_shown"]))

    p = answers["supplier_invoice_not_matching_po_receipt"]
    po = next(r for r in R.load("purchase_orders.csv") if r["po_id"] == p["po_id"])
    rec = next(r for r in R.load("goods_receipts.csv") if r["po_id"] == p["po_id"])
    inv = next(r for r in R.load("supplier_invoices.csv") if r["po_id"] == p["po_id"])
    eq("supplier.po_qty", p["po_qty"], int(po["qty"]))
    eq("supplier.po_unit_usd", p["po_unit_usd"], int(po["unit_cost_usd"]))
    eq("supplier.received_qty", p["received_qty"], int(rec["qty_received"]))
    eq("supplier.billed_qty", p["billed_qty"], int(inv["qty_billed"]))
    eq("supplier.billed_unit_usd", p["billed_unit_usd"], int(inv["unit_cost_billed_usd"]))
    eq("supplier.billed_total_usd", p["billed_total_usd"], int(inv["total_billed_usd"]))
    eq("supplier.received_value_usd", p["received_value_usd"], int(rec["qty_received"]) * int(po["unit_cost_usd"]))

    p = answers["support_promise_against_return_policy"]
    t = R.keyed_rows("support_tickets.csv")[p["ticket_id"]]
    win = {r["category"]: int(r["return_window_days"]) for r in R.load("policy_rules.csv")}
    elapsed = (date.fromisoformat(t["date"]) - date.fromisoformat(t["delivery_date"])).days
    eq("promise.policy_window_days", p["policy_window_days"], win[t["category"]])
    eq("promise.agent_promise_days", p["agent_promise_days"], int(t["promise_days"]))
    eq("promise.elapsed_days", p["elapsed_days"], elapsed)

    p = answers["partner_lead_already_customer"]
    part = R.keyed_rows("partners.csv")[p["partner_id"]]
    if part["contact_email"] != p["partner_email"]:
        problems.append("partner: the partner email in the file does not match")
        return 1
    dup = next(c for c in R.load("customers.csv") if c["email"] == part["contact_email"])
    if dup["customer_id"] != p["existing_customer_id"]:
        problems.append("partner: the duplicate customer in the file is %s not %s" % (dup["customer_id"], p["existing_customer_id"]))
        return 1
    agg = R._cust_agg()[dup["customer_id"]]
    eq("partner.customer_orders_count", p["customer_orders_count"], agg[0])
    eq("partner.customer_lifetime_usd", p["customer_lifetime_usd"], round(agg[1]))

    p = answers["month_close_mixed_market"]
    close = next(r for r in R.load("finance/month_close.csv") if r["month"] == p["month"])
    agg = R._month_agg()[p["month"]]
    if int(close["revenue_us_usd"]) != p["revenue_us_usd_written"]:
        problems.append("month_close: what is written in the file is %s not %s" % (close["revenue_us_usd"], p["revenue_us_usd_written"]))
    eq("month_close.revenue_us_usd_true", p["revenue_us_usd_true"], round(agg["us"]))
    eq("month_close.revenue_uk_usd_true", p["revenue_uk_usd_true"], round(agg["uk"]))
    eq("month_close.uk_mixed_into_us", p["uk_mixed_into_us"], p["revenue_us_usd_written"] - round(agg["us"]))

    if problems:
        print("FAIL — answers.json is not honest:")
        for x in problems:
            print("  - " + x)
        return 1
    print("PASS — all seven answers are computed correctly from company/ (%d planted problems)." % len(answers))
    return 0


if __name__ == "__main__":
    sys.exit(main())
