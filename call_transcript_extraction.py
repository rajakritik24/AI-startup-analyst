import json
import os
import re
import google.generativeai as genai
from dotenv import load_dotenv
import time
import functools
load_dotenv()

# --- Configuration ---
# This script uses the Google Generative AI library.
# 1. Install the library: pip install google-generativeai
# 2. Get your API key from Google AI Studio.
# 3. Set the GOOGLE_API_KEY environment variable in your system.
try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
except KeyError:
    print("Error: GOOGLE_API_KEY environment variable not set.")
    print("Please set it to your Google AI API key and try again.")
    exit()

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

# --- Core Functions ---

def read_transcript(file_path: str) -> str:
    """Reads the content of a text file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return None
    except Exception as e:
        print(f"An error occurred while reading the file: {e}")
        return None

@retry_with_backoff()
def analyze_transcript_with_ai(transcript_content: str) -> list[dict]:
    """
    Analyzes the transcript content using Google's Gemini model
    to extract startup pitch details.
    """
    print("--- Sending request to Gemini API ---")
    model = genai.GenerativeModel('gemini-1.5-pro')

    prompt = f'''
    You are an expert AI analyst. Analyze the following transcript of a startup pitch competition.
    Identify each startup that pitches and for each one, extract the following information:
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
    Do not include any explanatory text before or after the JSON.

    Transcript:
    ---
    {transcript_content}
    ---
    '''

    try:
        response = model.generate_content(prompt)
        
        # Clean the response to ensure it's valid JSON.
        # Gemini may wrap the JSON in ```json ... ``` markdown.
        text_response = response.text
        
        # Find the JSON block using a regular expression
        json_match = re.search(r'```json\s*([\s\S]*?)\s*```', text_response)
        
        if json_match:
            json_str = json_match.group(1)
        else:
            # If no markdown block is found, assume the entire response is the JSON string
            json_str = text_response

        # Parse the cleaned JSON string
        return json.loads(json_str)

    except Exception as e:
        print(f"An error occurred during AI analysis: {e}")
        if 'response' in locals():
            print("Full response from AI:", response.text)
        return []


def save_results(data: list[dict], output_path: str):
    """Saves the extracted data to a JSON file."""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        print(f"Successfully saved analysis to {output_path}")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")

# --- Main Execution ---

if __name__ == "__main__":
    # Define file paths
    transcript_file = os.path.join('transcripts', 'dublin_tech_summit.txt')
    result_file = os.path.join('results', 'analysis_results.json')

    # Create results directory if it doesn't exist
    os.makedirs('results', exist_ok=True)

    # --- Pipeline ---
    # 1. Read the transcript
    print(f"Reading transcript from: {transcript_file}")
    transcript = read_transcript(transcript_file)

    if transcript:
        # 2. Analyze the transcript with the Gemini model
        print("Analyzing transcript...")
        insights = analyze_transcript_with_ai(transcript)

        # 3. Save the results
        if insights:
            save_results(insights, result_file)
        else:
            print("Analysis returned no insights or an error occurred.")