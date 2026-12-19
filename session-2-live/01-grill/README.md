# Lab 1 -- Grill the client
Goal: turn a vague client message into a 3-line brief (TASK / RESULT / ACCEPT) by asking at most 5 questions, one at a time.
## Commands
```
cat client_message.txt        # the vague two-line request
claude "$(cat prompt.txt)"    # any coding agent: paste prompt.txt into it
# answer "ok" to take each recommended answer (5 questions max)
cat brief.txt                 # the brief your interview wrote
```
## What you should see (copied from a real run; your wording may differ)
```
Q1 Which one product should the page sell first?
-> recommended: sell the $49 knife set
> ok
... Q2 order action, Q3 proof, Q4 delivery, Q5 order button ...
wrote brief.txt
TASK: landing page that sells the $49 knife set
RESULT: offer.html
ACCEPT: test -f offer.html && grep -F '$49' offer.html && grep -qi 'free returns' offer.html
```
RESULT is only a file name; the ACCEPT command proves what is in it.
## Try
Delete one topic (say delivery) from prompt.txt, rerun in a fresh copy: the brief gets
thinner and ACCEPT checks less -- that is the cost of not grilling.
brief_example.txt is a sample a past run wrote; the agent writes brief.txt itself.
