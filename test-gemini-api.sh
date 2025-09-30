#!/bin/bash
set -e -E

GEMINI_API_KEY="AIzaSyCIdO5s4g8rfcQU1HLqr2KkBWsASnOCMQk"
MODEL_ID="gemini-2.5-pro"
GENERATE_CONTENT_API="streamGenerateContent"

cat << EOF > request.json
{
    "contents": [
      {
        "role": "user",
        "parts": [
          {
            "text": "Hello, can you respond with just 'API key works'?"
          }
        ]
      }
    ],
    "generationConfig": {
      "thinkingConfig": {
        "thinkingBudget": -1
      }
    }
}
EOF

echo "Testing Gemini API key..."
curl \
-X POST \
-H "Content-Type: application/json" \
"https://generativelanguage.googleapis.com/v1beta/models/${MODEL_ID}:${GENERATE_CONTENT_API}?key=${GEMINI_API_KEY}" \
-d '@request.json'