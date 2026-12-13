# Mission 1 — the five kinds of errors, and the 429 that waiting cannot fix

Command run, from the repo root:

```
python3 sessions/14-reliability-operations-dark-factory/tools/classify_errors.py sessions/14-reliability-operations-dark-factory/data/api_errors.jsonl
```

Pasted output:

```
e01  status 429 -> rate_limit       retry 1.2s (retry-after) 
e02  status 429 -> rate_limit       retry 2.7s (retry-after) 
e03  status 529 -> overloaded_5xx   retry 0.8s (backoff x jitter) 
e04  status 598 -> timeout          retry 1.2s (backoff x jitter) 
e05  status 400 -> bad_request      stop   stop: fix the request, the same body fails the same way
e06  status 401 -> auth             stop   stop: the key is wrong or revoked - no wait fixes it
e07  status 429 -> spend_cap        stop   NEVER retry - a spend cap: waiting never returns the credit
e08  status 400 -> spend_cap        stop   NEVER retry - a spend cap: waiting never returns the credit
e09  status 200 -> stream_200_error retry 0.9s (backoff x jitter) retry: status 200 was a lie - the stream died mid-way
e10  status 500 -> overloaded_5xx   retry 1.2s (backoff x jitter) 
e11  status 503 -> overloaded_5xx   retry 0.8s (backoff x jitter) 
e12  status 429 -> rate_limit       retry 1.1s (backoff x jitter) 
e13  status 598 -> timeout          retry 0.8s (backoff x jitter) 
e14  status 400 -> bad_request      stop   stop: fix the request, the same body fails the same way
e15  status 401 -> auth             stop   stop: the key is wrong or revoked - no wait fixes it
e16  status 200 -> stream_200_error retry 1.0s (backoff x jitter) retry: status 200 was a lie - the stream died mid-way
e17  status 429 -> spend_cap        stop   NEVER retry - a spend cap: waiting never returns the credit
e18  status 529 -> overloaded_5xx   retry 0.9s (backoff x jitter) 

kinds: rate_limit 3 | overloaded_5xx 4 | timeout 2 | stream_200_error 2 | bad_request 2 | auth 2 | spend_cap 3
retry pile 11 | stop pile 7
spend caps hiding in the error pile: 3 (status 429 x2, status 400 x1) - read the type and code in the body, not the status alone
stream traps (200 then an error event): 2 - a 200 alone is not success
total wait if each retry-pile event is retried once: 12.6 s
```

The three one-line answers:

- Retry pile: rate_limit (3), overloaded_5xx (4), timeout (2) and the two stream traps — 11 events, all temporary. Stop pile: bad_request (2), auth (2) and spend_cap (3) — 7 events where sending the same bytes again changes nothing.
- The two status-200 events are failures because the 200 only covered the start of the response: the stream then delivered an `overloaded_error` event mid-way — a 200 alone is not success.
- The tool refuses the three spend caps (never retries them) because a spend cap is not congestion: the account is out of credit, and no amount of waiting returns it — only topping up or raising the cap does, and until then every retry is a paid call that fails identically.

The sentence: to tell a real rate limit from a spend cap you read the error type and code in the response body (`insufficient_quota`, or a billing/credit-limit code), never the status alone — the status says 429 for both, the body says which one.
