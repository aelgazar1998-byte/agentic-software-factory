"""nosrv8.py -- step 8 when this machine does not allow a small local server."""
print("the small local server could not start on this machine, so no call is made here")
print("on a machine that allows it, this step shows the two calls for real, side by side:")
print("call A gets http 503 server busy two times, is tried again, and gets through on try 3")
print("call B gets http 402 no money left one time and stops at once - no retry, no second call")
print("rule: retry an error that can fix itself (busy); stop on one that cannot (no money).")
