# Quiz solutions

- **m2m-auth-l3-quiz:** Use the ECS task role. The platform supplies temporary credentials, so no long-lived access key can leak from an environment variable. Give the role a policy that allows only the needed bucket and actions.
- **m2m-auth-l3-scale:** Each API must store and rotate a key for every caller, so the number of keys grows with callers times APIs. A central authorization server needs one secret per caller and issues short-lived tokens with scopes.
