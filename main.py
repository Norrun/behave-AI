import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
import config

def main():
    
    if len(sys.argv)<= 1:
        print("Error: Priompt required")
        exit(1)
    

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    user_prompt = sys.argv[1]
    messages = [
        types.Content(role="user",parts=[types.Part(text=user_prompt)] ),
    ]
    content = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(system_instruction=config.SYSTEM_PROMPT)
        )
    print(content.text)
    
    if not "--verbose" in sys.argv:
        return
    print(f"User prompt: {user_prompt}")
    metadata = content.usage_metadata
    print(f"Prompt tokens: {metadata.prompt_token_count}")
    print(f"Response tokens: {metadata.candidates_token_count}")

if __name__ == "__main__":
    main()
