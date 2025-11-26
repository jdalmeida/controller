import google.generativeai as genai
import json
import os

def decompose_task(task_description, api_key):
    """
    Uses Google Gemini to decompose a high-level task into a list of browser-executable steps.
    """
    if not api_key:
        raise ValueError("API Key is required")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-pro')

    prompt = f"""
    You are an expert project manager and automation architect.
    Your goal is to break down the following user task into a sequential list of simple, actionable steps that a browser automation agent can execute.
    
    The agent can perform actions like:
    - Navigate to a URL
    - Click elements
    - Type text
    - Extract text
    - Scroll
    
    Task: "{task_description}"
    
    Return ONLY a valid JSON array of strings, where each string is a step. 
    Do not include markdown formatting (like ```json).
    
    Example output:
    ["Go to amazon.com", "Search for 'laptop'", "Click on the first result", "Get the price"]
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        # Clean up potential markdown formatting if Gemini adds it despite instructions
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        
        steps = json.loads(text)
        return steps
    except Exception as e:
        return [f"Error decomposing task: {str(e)}"]
