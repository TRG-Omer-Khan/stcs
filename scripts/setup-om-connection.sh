#!/bin/bash
set -e

echo "--- Running 'airflow db check' to verify connection ---"
airflow db check
echo "--- 'airflow db check' completed successfully. ---"

echo "--- Waiting for OpenMetadata to be available ---"

ADMIN_JWT_TOKEN=""
RETRY_COUNT=0
MAX_RETRIES=12
RETRY_DELAY=10

ENCODED_PASSWORD=$(echo -n "$OM_ADMIN_PASSWORD" | base64)

# Wait for OpenMetadata to be available
until [ -n "$ADMIN_JWT_TOKEN" ] || [ $RETRY_COUNT -ge $MAX_RETRIES ]; do
  RETRY_COUNT=$((RETRY_COUNT+1))
  echo "Attempt $RETRY_COUNT/$MAX_RETRIES: Authenticating as admin..."

  ADMIN_JWT_RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X POST \
    -H "Content-Type: application/json" \
    -d '{"email":"'"$OM_ADMIN_USER"'","password":"'"$ENCODED_PASSWORD"'"}' \
    $OM_SERVER_URL/api/v1/users/login)

  ADMIN_HTTP_STATUS=$(echo "$ADMIN_JWT_RESPONSE" | tail -n1 | cut -d: -f2)
  ADMIN_RESPONSE_BODY=$(echo "$ADMIN_JWT_RESPONSE" | sed '$d')
  
  if [ "$ADMIN_HTTP_STATUS" -eq 200 ] && echo "$ADMIN_RESPONSE_BODY" | grep -q "accessToken"; then
    ADMIN_JWT_TOKEN=$(echo "$ADMIN_RESPONSE_BODY" | python -c "import sys, json; print(json.load(sys.stdin).get('accessToken'))")
  else
    echo "Warning: Failed to get accessToken. Status: $ADMIN_HTTP_STATUS, Response: $ADMIN_RESPONSE_BODY"
    sleep $RETRY_DELAY
  fi
done

if [ -z "$ADMIN_JWT_TOKEN" ]; then
    echo "!!! CRITICAL: Could not get admin JWT token after $MAX_RETRIES attempts. Exiting."
    exit 1
fi
echo "--- Admin token acquired successfully ---"

echo "--- Creating OpenMetadata Bot: $OM_BOT_NAME ---"
BOT_CREATED=false
RETRY_COUNT=0
BOT_JWT_TOKEN=""
until $BOT_CREATED || [ $RETRY_COUNT -ge $MAX_RETRIES ]; do
    RETRY_COUNT=$((RETRY_COUNT+1))
    echo "Attempt $RETRY_COUNT/$MAX_RETRIES to create bot user and bot entity..."

    USER_PAYLOAD='{
      "name": "'"$OM_BOT_NAME"'",
      "email": "'"$OM_BOT_NAME@bots.local"'",
      "displayName": "'"$OM_BOT_NAME"'",
      "isBot": true,
      "authenticationMechanism": {
        "authType": "JWT",
        "config": {
          "JWTTokenExpiry": "Unlimited"
        }
      },
      "password": "'"$OM_BOT_PASSWORD"'",
      "botName": "'"$OM_BOT_NAME"'"
    }'

    USER_RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X PUT \
      -H "Authorization: Bearer $ADMIN_JWT_TOKEN" \
      -H "Content-Type: application/json" \
      -d "$USER_PAYLOAD" "$OM_SERVER_URL/api/v1/users")

    USER_HTTP_STATUS=$(echo "$USER_RESPONSE" | tail -n1 | cut -d: -f2)
    USER_BODY=$(echo "$USER_RESPONSE" | sed '$d')

    BOT_JWT_TOKEN=$(echo "$USER_BODY" | python -c "import sys, json; print(json.load(sys.stdin).get('authenticationMechanism', {}).get('config', {}).get('JWTToken'))")

    BOT_PAYLOAD='{
      "name": "'"$OM_BOT_NAME"'",
      "displayName": "'"$OM_BOT_NAME"'",
      "botUser": "'"$OM_BOT_NAME"'"
    }'

    BOT_HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST \
      -H "Authorization: Bearer $ADMIN_JWT_TOKEN" \
      -H "Content-Type: application/json" \
      -d "$BOT_PAYLOAD" "$OM_SERVER_URL/api/v1/bots")

    if ([ "$USER_HTTP_STATUS" -eq 200 ] || [ "$USER_HTTP_STATUS" -eq 201 ] || [ "$USER_HTTP_STATUS" -eq 409 ]) && \
       ([ "$BOT_HTTP_STATUS" -eq 201 ] || [ "$BOT_HTTP_STATUS" -eq 409 ]) && \
       [ -n "$BOT_JWT_TOKEN" ]; then
        echo "--- Bot user/entity created and token acquired ---"
        BOT_CREATED=true
    else
        echo "Warning: Bot creation failed or no token found. Retrying..."
        sleep $RETRY_DELAY
    fi
done

if ! $BOT_CREATED; then
    echo "!!! CRITICAL: Could not create bot and acquire token. Exiting."
    exit 1
fi

# Set Airflow variables
OM_CONNECTION_STRING="openmetadata://?host=$OM_SERVER_URL&auth_provider=openmetadata&security_config_token=$BOT_JWT_TOKEN"
echo "--- Setting Airflow variables via CLI ---"
airflow variables set OPENMETADATA_BOT_JWT "$BOT_JWT_TOKEN"
airflow variables set AIRFLOW_CONN_OPENMETADATA_DEFAULT "$OM_CONNECTION_STRING"
echo "--- Airflow variables configured successfully ---"
