import os
import re
import json
import google.generativeai as genai
from dotenv import load_dotenv
from typing import List, Dict, Any
import time
import functools

load_dotenv()

try:
    api_key = os.environ["GOOGLE_API_KEY"]
    if not api_key:
        raise KeyError
    genai.configure(api_key=api_key)
except KeyError:
    raise Exception("Error: GOOGLE_API_KEY environment variable not set or empty.")

def retry_with_backoff(retries=5, backoff_in_seconds=2):
    """
    Decorator for retrying a function with exponential backoff.
    """
    def rwb(f):
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            x = 0
            while True:
                try:
                    return f(*args, **kwargs)
                except Exception as e:
                    if x == retries:
                        raise e
                    else:
                        sleep = backoff_in_seconds * 2 ** x
                        print(f"Error in {f.__name__}: {e}. Retrying in {sleep} seconds.")
                        time.sleep(sleep)
                        x += 1
        return wrapper
    return rwb

@retry_with_backoff()
def extract_insights_from_text(text_content: str) -> List[Dict[str, Any]]:
    """
    Analyzes text content using Google's Gemini model to extract details for all startups.
    """
    print("--- Sending request to Gemini API for multi-startup analysis ---")
    model = genai.GenerativeModel('gemini-1.5-pro')

    prompt = f'''
    You are an expert AI analyst. Analyze the following transcript of a startup pitch competition.
    Identify ALL startups that are pitching and for each one, extract the following information:

    - startup_name: The name of the startup.
    - summary: A concise summary of the business.
    - founders: Information about the founders.
    - problem_statement: The problem the startup is solving.
    - solution: The solution they offer.
    - funding: A dictionary with 'raised' and 'seeking' amounts.
    - market: A dictionary with 'size' and 'traction' details.
    - risks: Potential risks or challenges mentioned or implied.
    - key_insights: Unique advantages or important takeaways from the pitch.

    Respond with ONLY a valid JSON array of objects, where each object represents a startup.
    Do not include any explanatory text or markdown.

    Transcript:
    ---
    {text_content}
    ---
    '''

    try:
        response = model.generate_content(prompt)
        
        text_response = response.text
        json_match = re.search(r'```json\s*([\s\S]*?)\s*```', text_response)
        
        if json_match:
            json_str = json_match.group(1)
        else:
            json_str = text_response

        # The response should be a list of dictionaries
        return json.loads(json_str)

    except Exception as e:
        print(f"An error occurred during AI analysis: {e}")
        if 'response' in locals():
            print("Full response from AI:", response.text)
        return [{"error": "Failed to analyze text with AI."}]
