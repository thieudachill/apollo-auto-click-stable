# gemini_client.py
# This file will contain all the logic for interacting with the Gemini API.

import os
import google.generativeai as genai
from PIL import Image
import io
from typing import Tuple

# --- Configuration ---
# Load API Key from environment variables
# We will configure the library just-in-time inside the function
# to ensure environment variables from the main script are loaded.

# Model Configuration
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-1.5-flash')
GEMINI_TEMPERATURE = float(os.getenv('GEMINI_TEMPERATURE', '0.1'))
GEMINI_MAX_OUTPUT_TOKENS = int(os.getenv('GEMINI_MAX_OUTPUT_TOKENS', '2048'))
GEMINI_SAFETY_SETTINGS = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

# --- Core API Client ---

def analyze_image_with_gemini(prompt: str, image: Image.Image, api_key: str) -> Tuple[str, bool]:
    """
    Analyzes an image with a given prompt using the Gemini API.

    Args:
        prompt: The text prompt to guide the analysis.
        image: A Pillow Image object of the screenshot.
        api_key: The Google Gemini API key.

    Returns:
        A tuple containing the response text from Gemini and a boolean indicating success.
    """
    if not api_key or api_key == 'your_gemini_api_key_here':
        return "Gemini API key not provided or is a placeholder.", False
        
    try:
        genai.configure(api_key=api_key)
        print("🤖 Contacting Gemini AI for analysis...")
        
        # Initialize the model with safety settings and generation config
        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            safety_settings=GEMINI_SAFETY_SETTINGS,
            generation_config={
                "temperature": GEMINI_TEMPERATURE,
                "max_output_tokens": GEMINI_MAX_OUTPUT_TOKENS,
            }
        )
        
        # Generate content
        response = model.generate_content([prompt, image])
        
        # Check for empty or blocked response
        if not response.text:
            if response.prompt_feedback.block_reason:
                error_msg = f"Gemini request blocked. Reason: {response.prompt_feedback.block_reason.name}"
                print(f"❌ {error_msg}")
                return error_msg, False
            else:
                error_msg = "Gemini returned an empty response. This may be due to content policies or an issue with the prompt."
                print(f"❌ {error_msg}")
                return error_msg, False

        print("✅ Gemini analysis received.")
        return response.text, True

    except genai.types.generation_types.StopCandidateException as e:
        error_message = f"Gemini generation stopped unexpectedly: {e}"
        print(f"❌ {error_message}")
        return error_message, False
    except genai.types.BlockedPromptException as e:
        error_message = f"Gemini prompt was blocked: {e}"
        print(f"❌ {error_message}")
        return error_message, False
    except Exception as e:
        # Catch other potential API errors
        error_message = f"An unexpected error occurred with the Gemini API: {e}"
        print(f"❌ {error_message}")
        return error_message, False

# --- Test Function ---
def test_gemini_client():
    """A simple test function to verify the client is working."""
    print("\n--- Running Gemini Client Test ---")
    
    # This requires a 'test_image.png' in the root directory
    test_image_path = 'checkbox.png' 
    
    if not os.path.exists(test_image_path):
        print(f"Error: Test image '{test_image_path}' not found. Cannot run test.")
        return

    try:
        with Image.open(test_image_path) as img:
            test_prompt = "Describe this image in one sentence."
            api_key = os.getenv('GEMINI_API_KEY')
            response, success = analyze_image_with_gemini(test_prompt, img, api_key)
            
            print("\n--- Test Result ---")
            print(f"Success: {success}")
            print(f"Response: {response}")
            print("-------------------")

    except Exception as e:
        print(f"An error occurred during the test: {e}")

if __name__ == '__main__':
    # This allows running the test directly
    from dotenv import load_dotenv
    load_dotenv()
    test_gemini_client() 