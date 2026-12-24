"""pay9.py -- step 9: the same refund twice, with and without an idempotency number."""
AMOUNT = 12.50

def pay(key, seen, log):
    """One payment request at the server. With a seen number it pays nothing new."""
    if key and key in seen:
        return
    seen.add(key)
    log.append(AMOUNT)

def run(key):
    """The same request arrives two times, because of a retry."""
    seen, log = set(), []
    pay(key, seen, log)
    pay(key, seen, log)
    return log

print("this step is a small script standing in for a payments server - no AI, no network")
print("a retry sent the same refund request two times: refund r-1042 for $%.2f" % AMOUNT)
a = run(None)
b = run("idem-1042")
print("without an idempotency number: the refund was paid %d times, the customer got $%.2f" % (len(a), sum(a)))
print("with an idempotency number (idem-1042): the refund was paid %d time%s, the customer got $%.2f" %
      (len(b), "" if len(b) == 1 else "s", sum(b)))
print("idempotency = the same request twice has the same effect as once. the number is how it knows.")
