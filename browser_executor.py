import asyncio
from browser_use import Agent, Browser
from langchain_google_genai import ChatGoogleGenerativeAI

class BrowserExecutor:
    def __init__(self, api_key):
        self.api_key = api_key
        # Initialize the browser once to maintain state across steps
        self.browser = Browser()
        # Initialize the LLM
        self.llm = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=api_key)

    async def execute_step(self, step_description):
        """
        Executes a single step using a fresh Agent but the shared Browser instance.
        """
        agent = Agent(
            task=step_description,
            llm=self.llm,
            browser=self.browser
        )
        
        # Run the agent
        result = await agent.run()
        return result

    async def close(self):
        """Closes the browser instance."""
        await self.browser.close()
