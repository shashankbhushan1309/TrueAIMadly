import streamlit as st
from dotenv import load_dotenv
load_dotenv()

import json
import asyncio
from agents.planner import planner
from agents.executor import execute_parallel
from agents.verifier import verifier

st.set_page_config(page_title="AI Operations Assistant", page_icon="🤖", layout="wide")

st.title("🤖 AI Operations Assistant")
st.markdown("""
This assistant accepts natural language tasks, plans execution steps, interacts with real APIs (GitHub, WeatherAPI), and verifies the results.
""")

# Sidebar with Architecture Info
with st.sidebar:
    st.header("Architecture")
    st.markdown("""
    **1. Planner Agent:**
    - Converts task to JSON plan
    - Selects tools
    
    **2. Executor Agent:**
    - Executes steps in parallel
    - Calls GitHub/Weather APIs
    
    **3. Verifier Agent:**
    - Validates results
    - formats final answer
    """)
    
    st.header("Capabilities")
    st.markdown("- Multi-agent reasoning")
    st.markdown("- structured JSON outputs")
    st.markdown("- Real Integration: GitHub & WeatherAPI")

# Main Interface
task_input = st.text_area("Enter your task:", height=100, placeholder="Example: Find the definition of 'agentic' on GitHub and get the weather in San Francisco.")

if st.button("Run Task", type="primary"):
    if not task_input:
        st.warning("Please enter a task first.")
    else:
        try:
            # 1. Planning Phase
            with st.status("🧠 Planning...", expanded=True) as status:
                st.write("Generating execution plan...")
                plan_response = planner.run(task_input)
                # Handle potential different response types from agno
                plan_content = plan_response.content if hasattr(plan_response, 'content') else plan_response
                # Clean up markdown code blocks if present
                if isinstance(plan_content, str):
                    plan_content = plan_content.replace("```json", "").replace("```", "").strip()
                
                try:
                    plan_json = json.loads(plan_content)
                    st.json(plan_json)
                except json.JSONDecodeError:
                    st.text(plan_content)
                
                status.update(label="✅ Plan Created", state="complete", expanded=False)

            # 2. Execution Phase
            with st.status("⚙️ Executing...", expanded=True) as status:
                st.write("Running tools in parallel...")
                # execute_parallel expects the JSON string or dict
                execution_results = execute_parallel(plan_content)
                st.write("Execution Results:")
                st.json(execution_results)
                status.update(label="✅ Execution Complete", state="complete", expanded=False)

            # 3. Verification Phase
            with st.status("🔍 Verifying...", expanded=True) as status:
                st.write("Validating and formatting output...")
                final_response = verifier.run(execution_results)
                final_content = final_response.content if hasattr(final_response, 'content') else final_response
                status.update(label="✅ Verification Complete", state="complete", expanded=False)

            # Final Result Area
            st.divider()
            st.subheader("🎉 Final Answer")
            try:
                # Try to parse as JSON for pretty printing if possible
                final_json = json.loads(final_content)
                st.json(final_json)
            except:
                st.markdown(final_content)

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
