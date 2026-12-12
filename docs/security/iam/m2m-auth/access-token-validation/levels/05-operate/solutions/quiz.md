# Quiz solutions

- **access-token-validation-l5-quiz:** First publish the new public key in the JWKS (announce). Then sign new tokens with the new key (switch). Remove the old key only after the longest token lifetime plus a margin (retire).
- **access-token-validation-l5-failclosed:** Reject the request, for example with 401 or 503. If the API allowed requests whenever the check failed, any outage or blocked connection would let attackers in.
