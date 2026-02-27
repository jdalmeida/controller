from openai import AzureOpenAI
import json

def decompose_task(task_description, azure_endpoint, azure_api_key, model="gpt-5"):
    """
    Uses Azure OpenAI to decompose a high-level task into a list of browser-executable steps.
    """
    if not azure_endpoint or not azure_api_key:
        raise ValueError("Azure endpoint and API key are required")

    # Ensure endpoint ends with /
    if not azure_endpoint.endswith('/'):
        azure_endpoint += '/'
    
    client = AzureOpenAI(
        azure_endpoint=azure_endpoint,
        api_key=azure_api_key,
        api_version="2024-12-01-preview"  # Updated to latest stable version
    )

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
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that breaks down tasks into browser automation steps."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        text = response.choices[0].message.content.strip()
        
        # Clean up potential markdown formatting
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        
        steps = json.loads(text)
        return steps
    except Exception as e:
        return [f"Error decomposing task: {str(e)}"]
