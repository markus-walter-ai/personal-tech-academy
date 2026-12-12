# Exercise solution

Billing Service sends its client credentials to the authorization server and receives an access token with orders.read. It sends GET /orders/42 with that token to Order Service. An expired token typically results in 401. A valid read-only token cannot authorize deletion; 403 is typical. An ECS task role supplies temporary AWS credentials for a SigV4-signed call to an IAM-protected API Gateway route.
