import google.generativeai as genai
import config

def initialize_gemini():
    """
    Configures the Gemini API with the provided API key.
    """
    if not config.GEMINI_API_KEY or config.GEMINI_API_KEY == "YOUR_API_KEY_HERE":
        print("Warning: GEMINI_API_KEY is not set in config.py")
        return

    try:
        genai.configure(api_key=config.GEMINI_API_KEY)
        print("Gemini API initialized successfully.")
    except Exception as e:
        print(f"Error initializing Gemini API: {e}")

def ask_gemini(context: str, question: str) -> str:
    """
    Sends a prompt to the Gemini model including the context and question.
    
    Args:
        context (str): The highlighted text from the browser.
        question (str): The user's question about the text.
        
    Returns:
        str: The AI's response.
    """
    try:
        # Construct the prompt
        prompt = f"Context:\n---\n{context}\n---\n\nUser Request: {question}\n\nPlease fulfill the request based on the provided context (e.g., answer the question, translate, summarize, etc.)."
        
        # Instantiate the model
        # Using 'gemini-pro' as a standard text model. 
        # You can switch to 'gemini-1.5-pro-latest' if available and needed.
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Generate content
        response = model.generate_content(prompt)
        
        # Return the text
        return response.text
    except Exception as e:
        error_msg = f"Error querying Gemini: {e}"
        print(error_msg)
        return error_msg
