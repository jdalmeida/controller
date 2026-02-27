import asyncio
import os
from browser_use import Agent, Browser
from langchain_openai import AzureChatOpenAI
from typing import Any, Dict, List, Optional
from langchain_core.messages import BaseMessage


class AzureOpenAIWrapper(AzureChatOpenAI):
    """
    Wrapper for AzureChatOpenAI that removes unsupported parameters
    like reasoning_effort before sending to Azure OpenAI API.
    """
    
    # Allow browser-use to dynamically add attributes (like tracked ainvoke)
    model_config = {"extra": "allow", "arbitrary_types_allowed": True}
    
    @property
    def provider(self) -> str:
        """Return provider name that browser-use expects."""
        return "azure"
    
    def _create_chat_result(self, response: Any) -> Any:
        """Override to ensure we don't pass unsupported parameters."""
        return super()._create_chat_result(response)
    
    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> Any:
        """Override to filter out reasoning_effort parameter."""
        # Remove reasoning_effort if present
        filtered_kwargs = {k: v for k, v in kwargs.items() if k != 'reasoning_effort'}
        return super()._generate(messages, stop, run_manager, **filtered_kwargs)
    
    async def _agenerate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> Any:
        """Override async version to filter out reasoning_effort parameter."""
        # Remove reasoning_effort if present
        filtered_kwargs = {k: v for k, v in kwargs.items() if k != 'reasoning_effort'}
        return await super()._agenerate(messages, stop, run_manager, **filtered_kwargs)


class BrowserExecutor:
    def __init__(self, azure_endpoint, azure_api_key, model="gpt-5"):
        self.azure_endpoint = azure_endpoint
        self.azure_api_key = azure_api_key
        self.model = model
        
        # Set environment variables for Azure OpenAI
        os.environ["AZURE_OPENAI_ENDPOINT"] = azure_endpoint
        os.environ["AZURE_OPENAI_API_KEY"] = azure_api_key
        
        # Initialize the browser once with keep_alive to maintain state across Agent runs
        self.browser = Browser(
            headless=False,
            keep_alive=True  # Keep browser alive between agent runs
        )
        
        # Initialize the LLM with our custom wrapper
        # This prevents reasoning_effort from being sent to Azure
        self.llm = AzureOpenAIWrapper(
            azure_endpoint=azure_endpoint,
            api_key=azure_api_key,
            azure_deployment=model,  # Your deployment name
            api_version="2024-08-01-preview",  # Use a stable API version without reasoning support
            temperature=0.7,
            timeout=120,
            max_retries=2
        )

    async def execute_step(self, step_description):
        """
        Executes a single step using a fresh Agent but the shared Browser instance.
        The browser will stay alive between steps thanks to keep_alive=True.
        """
        try:
            # Create agent - use vision for better results but avoid reasoning parameters
            agent = Agent(
                task=step_description,
                llm=self.llm,
                browser=self.browser,
                use_vision=False,  # Disable vision to avoid additional API complexity
                max_failures=2  # Reduce max failures to fail faster
            )
            
            # Run the agent
            result = await agent.run()
            return result
        except Exception as e:
            # Enhanced error handling
            error_msg = str(e)
            if "reasoning_effort" in error_msg.lower():
                raise Exception(
                    f"Azure OpenAI deployment '{self.model}' doesn't support reasoning_effort parameter. "
                    "This parameter is only available for o1/o3 reasoning models. "
                    "Your current deployment appears to be a standard GPT-4/GPT-5 model. "
                    f"Original error: {error_msg}"
                )
            elif "400" in error_msg:
                raise Exception(
                    f"Azure OpenAI API error (400 Bad Request). "
                    f"This might be due to unsupported parameters or API version mismatch. "
                    f"Deployment: {self.model}, API Version: 2024-08-01-preview. "
                    f"Original error: {error_msg}"
                )
            raise

    async def close(self):
        """Closes the browser instance."""
        await self.browser.stop()
