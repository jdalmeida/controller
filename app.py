import streamlit as st
import asyncio
import os
from dotenv import load_dotenv
from project_manager import decompose_task
from browser_executor import BrowserExecutor

# Load environment variables
load_dotenv()

st.set_page_config(page_title="AI Browser Agent", page_icon="🤖", layout="wide")

st.title("🤖 AI Browser Agent")
st.markdown("Automate browser tasks using Gemini and Browser-Use.")

# Sidebar for Configuration
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input("Google API Key", type="password", value=os.getenv("GOOGLE_API_KEY", ""))
    if not api_key:
        st.warning("Please enter your Google API Key to proceed.")

# Main Interface
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Task Input")
    task_input = st.text_area("Enter your task in natural language:", height=150, placeholder="Example: Find the cheapest iPhone 15 on Amazon and tell me the price.")
    
    if st.button("Plan Task", type="primary"):
        if not api_key:
            st.error("API Key is required.")
        elif not task_input:
            st.error("Please enter a task.")
        else:
            with st.spinner("Decomposing task..."):
                steps = decompose_task(task_input, api_key)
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
                executor = BrowserExecutor(api_key)
                try:
                    for i, step in enumerate(st.session_state['steps']):
                        with status_container:
                            st.info(f"▶️ Executing Step {i+1}: {step}")
                        
                        result = await executor.execute_step(step)
                        
                        with status_container:
                            st.success(f"✅ Step {i+1} Completed")
                            with st.expander(f"Result for Step {i+1}"):
                                st.write(result)
                except Exception as e:
                    st.error(f"Error during execution: {str(e)}")
                finally:
                    await executor.close()
                    st.success("All steps completed (or stopped).")

            # Run the async loop
            asyncio.run(run_execution())

    elif 'steps' not in st.session_state:
        st.info("Enter a task and click 'Plan Task' to see the steps here.")
