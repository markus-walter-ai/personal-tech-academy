# Solutions

## Exercise

The first gets 200; the second can fail TLS establishment; the third can connect but receives 403 under the example policy.

## Quiz

No. It authenticates the peers; the receiver still enforces the operation's permissions.

## Interview

The client checks the server in both. With mTLS, the server also requests and verifies the client's certificate and key proof.
