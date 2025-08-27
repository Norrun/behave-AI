import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
import config
import functions.get_files_info as get_file_info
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
        config=types.GenerateContentConfig(tools=[get_file_info.available_functions],system_instruction=config.SYSTEM_PROMPT)
        )
    print(content.text)
    if len(content.function_calls) > 0:
        for function_call_part in content.function_calls:
            print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    if not "--verbose" in sys.argv:
        return
    print(f"User prompt: {user_prompt}")
    metadata = content.usage_metadata
    print(f"Prompt tokens: {metadata.prompt_token_count}")
    print(f"Response tokens: {metadata.candidates_token_count}")

if __name__ == "__main__":
    main()
