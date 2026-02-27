import streamlit as st
import asyncio
import os
import sys
from dotenv import load_dotenv
from project_manager import decompose_task
from browser_executor import BrowserExecutor

# Set Windows event loop policy for subprocess support
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Load environment variables
load_dotenv()

st.set_page_config(page_title="AI Browser Agent", page_icon="🤖", layout="wide")

st.title("🤖 AI Browser Agent")
st.markdown("Automate browser tasks using Azure OpenAI and Browser-Use.")

# Sidebar for Configuration
with st.sidebar:
    st.header("Configuration")
    azure_endpoint = st.text_input(
        "Azure OpenAI Endpoint", 
        value=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
        placeholder="https://your-resource.openai.azure.com/"
    )
    azure_api_key = st.text_input(
        "Azure OpenAI API Key", 
        type="password", 
        value=os.getenv("AZURE_OPENAI_API_KEY", "")
    )
    model = st.text_input(
        "Model Deployment Name",
        value=os.getenv("AZURE_OPENAI_MODEL", "gpt-5"),
        help="The name of your deployed model in Azure"
    )
    
    if not azure_endpoint or not azure_api_key:
        st.warning("Please enter your Azure OpenAI credentials to proceed.")

# Main Interface
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Task Input")
    task_input = st.text_area("Enter your task in natural language:", height=150, placeholder="Example: Find the cheapest iPhone 15 on Amazon and tell me the price.")
    
    if st.button("Plan Task", type="primary"):
        if not azure_endpoint or not azure_api_key:
            st.error("Azure credentials are required.")
        elif not task_input:
            st.error("Please enter a task.")
        else:
            with st.spinner("Decomposing task..."):
                steps = decompose_task(task_input, azure_endpoint, azure_api_key, model)
                st.session_state['steps'] = steps
                st.session_state['task_input'] = task_input
                st.success("Task planned successfully!")

with col2:
    st.subheader("Execution Progress")
    
    if 'steps' in st.session_state and st.session_state['steps']:
        st.write("### Planned Steps:")
        for i, step in enumerate(st.session_state['steps']):
            st.write(f"{i+1}. {step}")
        
        if st.button("Execute Task"):
            st.write("---")
            st.write("### Execution Log")
            
            # Create a placeholder for updates
            status_container = st.container()
            
            async def run_execution():
                executor = BrowserExecutor(azure_endpoint, azure_api_key, model)
                try:
                    for i, step in enumerate(st.session_state['steps']):
                        with status_container:
                            st.info(f"▶️ Executing Step {i+1}/{len(st.session_state['steps'])}: {step}")
                        
                        result = await executor.execute_step(step)
                        
                        with status_container:
                            st.success(f"✅ Step {i+1} Completed")
                            with st.expander(f"Result for Step {i+1}"):
                                st.write(result)
                except Exception as e:
                    st.error(f"Error during execution: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
                finally:
                    await executor.close()
                    st.success("All steps completed. Browser closed.")

            # Run the async loop
            asyncio.run(run_execution())

    elif 'steps' not in st.session_state:
        st.info("Enter a task and click 'Plan Task' to see the steps here.")
