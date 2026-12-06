# PRACTICE DATA - invented for training
## The order-desk spec — draft 1 (Atlantis Desk, a fictional shop, invented for training)

The states an order can be in: paid, packed, shipped, delivered, cancelled, returned.

The rules, exactly as the draft says them:

- R1: An order in state paid ships within 3 business days.
- R2: An order in state paid waits 5 business days for a fraud check before anything moves.
- R3: An order in state delivered can be returned within 30 days.
- R4: An order in state cancelled is refunded within 7 business days.
