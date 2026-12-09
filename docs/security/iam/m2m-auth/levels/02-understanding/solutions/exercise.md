# Exercise solution

A JWT access token can be a bearer credential issued by client credentials. JWT validation uses trusted signing keys and claim checks; opaque introspection asks the issuer. Wrong audience fails token validation; missing scope fails permission. Kerberos fits the domain example; an ECS task role with SigV4 fits the AWS API.
