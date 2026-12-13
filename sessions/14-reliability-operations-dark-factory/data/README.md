PRACTICE DATA - invented for training.

Everything in this folder is invented for the session 14 exercises and models no
real provider, account or bill. The error events, the retry plan, the token
counts and the batch results are made up so the reliability ideas can be
measured on small, fixed records instead of a live provider. The ticket rows
inside the batch requests echo the shape of company/support_tickets.csv (a
fictional training company) - the usage numbers are invented.

- api_errors.jsonl    18 recorded provider error events: status, body type and
                      code, retry-after where the provider sent one, and two
                      events that returned 200 and then failed mid-stream.
- loop_plan.jsonl     3 jobs with a scripted failure sequence each, a per-call
                      cost and a fallback call, so a retry loop can be simulated
                      end to end without touching a real provider.
- batch_requests.jsonl  24 batch requests, one per practice ticket, each with a
                      unique custom_id and its planned token usage.
- batch_results.jsonl the returned batch results, deliberately shuffled: the
                      rows are NOT in submission order, one row lands in its
                      original position, and the four result states appear
                      (succeeded, failed, canceled, expired).
- pricing.csv         the practice price list: input and output per 1M tokens
                      and the 0.5 batch multiplier.
- genai_spans.jsonl   a practice two-turn conversation as spans with gen_ai
                      usage attributes: root spans carry the turn aggregate and
                      children repeat their own share, so summing the spans
                      double counts - the exact trap the session warns about.
