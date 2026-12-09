import jwt
from fastapi import FastAPI, Header, HTTPException


def create_app(resolve_key, issuer, audience, token_profile="at+jwt"):
    app = FastAPI()

    @app.get("/orders/{order_id}")
    def read_order(order_id: int, authorization: str = Header(default="")):
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise HTTPException(401, "Bearer token required", headers={"WWW-Authenticate": "Bearer"})
        try:
            header = jwt.get_unverified_header(token)
            if header.get("alg") != "RS256":
                raise jwt.InvalidTokenError("Unexpected algorithm")
            if token_profile == "at+jwt" and header.get("typ") != "at+jwt":
                raise jwt.InvalidTokenError("Unexpected token type")
            claims = jwt.decode(
                token, resolve_key(token), algorithms=["RS256"],
                issuer=issuer, audience=audience,
                options={"require": ["exp", "iss", "aud", "sub", "iat"]},
            )
            if token_profile == "keycloak" and claims.get("typ") != "Bearer":
                raise jwt.InvalidTokenError("Expected Keycloak access token")
        except (jwt.PyJWTError, ValueError):
            raise HTTPException(401, "Invalid access token", headers={"WWW-Authenticate": 'Bearer error="invalid_token"'})
        scope = claims.get("scope", "")
        if not isinstance(scope, str) or "orders.read" not in scope.split():
            raise HTTPException(403, "Missing permission", headers={"WWW-Authenticate": 'Bearer error="insufficient_scope", scope="orders.read"'})
        return {"id": order_id}

    return app
