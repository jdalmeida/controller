try:
    import streamlit
    import google.generativeai
    import browser_use
    import dotenv
    import playwright
    import langchain_google_genai
    print("All imports successful!")
except ImportError as e:
    print(f"Import failed: {e}")
