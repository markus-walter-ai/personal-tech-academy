# Solutions

## Exercise

Both peers verify the certificate and key proof before HTTP. New connections may fail after expiry; renew and verify before the deadline, and handle existing sessions separately.

## Quiz

Check the expected identity, trust chain, validity and configuration; do not disable certificate validation.

## Interview

mTLS can authenticate the OAuth client and optionally bind the access token to the client's certificate; the API still checks token validity and permission.
