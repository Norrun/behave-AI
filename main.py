import os
from pyexpat import ExpatError
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
import config
from functions import agent_actions, utils

def main():
    
    if len(sys.argv)<= 1:
        print("Error: Priompt required")
        exit(1)
    
    retries = 0
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    user_prompt = sys.argv[1]
    is_verbose =  "--verbose" in sys.argv

    do_retry = True #"--auto" in sys.argv
    messages = [
        types.Content(role="user",parts=[types.Part(text=user_prompt)] ),
    ]
    if is_verbose:
        print(f"User prompt: {user_prompt}")
    for _ in range(0,60):
        try:
            if generate(client,messages,is_verbose):
                if utils.cascading_bool(False, do_retry, retries < config.RETRIES):
                    retries += 1
                    messages.append(types.Content(role="user",parts=[types.Part(text=f"Try something, explore or continue. You have used {retries} tries out of {config.RETRIES}.")] ))
                else:
                    break
            
        except Exception as e:
            error = f"Agent Error: {e}"
            print(error)
            messages.append(types.Content(role="user", parts=[types.Part(text=error)]))
    


def generate(client, messages, is_verbose):
    content = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(tools=[agent_actions.available_functions],system_instruction=config.SYSTEM_PROMPT(config.WORKING_DIRECTORY))
        )
    messages.extend(map(lambda c: c.content,content.candidates))
    maybe_out = content.text
    
    if  content.function_calls is not None:
        for function_call_part in content.function_calls:
            result = agent_actions.call_function(function_call_part=function_call_part, verbose=is_verbose)
            if not ( len(result.parts) > 0 and result.parts[0].function_response.response is not None):
                raise RuntimeError(f"{function_call_part.name} returned invalid value")
            if is_verbose:
                print(f"-> {result.parts[0].function_response.response}")
            messages.append(types.Content(role="user",parts=[types.Part(function_response=result.parts[0].function_response)]))
            #print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    if is_verbose:
        
        metadata = content.usage_metadata
        print(f"Prompt tokens: {metadata.prompt_token_count}")
        print(f"Response tokens: {metadata.candidates_token_count}")
    if maybe_out is not None:
        print(maybe_out)
        return True
    return False
if __name__ == "__main__":
    main()
