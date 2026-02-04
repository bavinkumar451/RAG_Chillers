import google.generativeai as genai

GOOGLE_API_KEY = "AIzaSyAZEsHCesucJRw6vR-OmE0m7tsLik-NEy0"
genai.configure(api_key=GOOGLE_API_KEY)

print("Checking available Gemini models...\n")

try:
    models = genai.list_models()
    print("Available models:")
    for model in models:
        if 'generateContent' in model.supported_generation_methods:
            print(f"  - {model.name}")
except Exception as e:
    print(f"Error: {e}")
    print("\nThe API key may be invalid or not activated.")
    print("Get a new key at: https://aistudio.google.com/app/apikey")
