#!/bin/bash
set -e

# Generate a strong JWT_SECRET_KEY if not already set in .env
if [ -z "$JWT_SECRET_KEY" ]; then
    echo "JWT_SECRET_KEY not found in .env, generating a new one..."
    # Generate a 32-byte (256-bit) URL-safe base64 encoded string
    GENERATED_JWT_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    echo "JWT_SECRET_KEY=$GENERATED_JWT_SECRET_KEY" >> .env
    export JWT_SECRET_KEY=$GENERATED_JWT_SECRET_KEY
    echo "Generated JWT_SECRET_KEY and added to .env"
fi

if [ ! -f .admin_credentials ]; then
    echo "Admin credentials file not found, generating new admin credentials..."
    ADMIN_USER="admin"
    # Generate a random password and hash it using Python's passlib
    ADMIN_PASSWORD_RAW=$(python3 -c "import secrets; print(secrets.token_urlsafe(12))")
    ADMIN_PASSWORD_HASH=$(python3 -c "from passlib.context import CryptContext; print(CryptContext(schemes=['bcrypt'], deprecated='auto').hash('$ADMIN_PASSWORD_RAW'))")
    
    echo "${ADMIN_USER}:${ADMIN_PASSWORD_HASH}" > .admin_credentials
    
    echo "***********************************************"
    echo "******* ADMIN CREDENTIALS GENERATED ***********"
    echo "Username: ${ADMIN_USER}"
    echo "Password: ${ADMIN_PASSWORD_RAW}"
    echo "***********************************************"
    echo "Please keep these credentials secure. You will use them to log in at /login."
fi

exec "$@"
