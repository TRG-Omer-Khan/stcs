#!/usr/bin/env python3

import os
import google.generativeai as genai

# Test the API key with Python library
api_key = "AIzaSyCIdO5s4g8rfcQU1HLqr2KkBWsASnOCMQk"
model_name = "gemini-1.5-pro"

try:
    print(f"Testing with API key: {api_key[:20]}...")
    print(f"Using model: {model_name}")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)

    response = model.generate_content("Hello, respond with just 'Python API works'")
    print(f"✅ Success: {response.text}")

except Exception as e:
    print(f"❌ Error: {e}")

    # Try with gemini-pro
    try:
        print("\nTrying with gemini-pro model...")
        model2 = genai.GenerativeModel("gemini-pro")
        response2 = model2.generate_content("Hello, respond with just 'Python API works'")
        print(f"✅ Success with gemini-pro: {response2.text}")
    except Exception as e2:
        print(f"❌ Error with gemini-pro: {e2}")