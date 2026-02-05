from agno.agent import Agent
from llm.model import get_model
from tools.github_tool import GitHubTool
from tools.weather_tool import WeatherTool
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

executor = Agent(
    name="Executor Agent",
    role="Execute steps using tools",
    model=get_model("llama-3.3-70b-versatile"),
    tools=[ 
        GitHubTool(),
        WeatherTool()
    ],
    instructions="""so your task is to execute the plan steps using the tools.
    Also if Delhi is asked in the input, then use the weather tool to get the weather of Delhi, india.
    and for any indian city use the weather tool to get the weather of that city, india.
    format is like this for that tool for indian cities
    format of for the indian cities , curl "http://api.weatherapi.com/v1/current.json?key=&q=Delhi,India"
    """
    # instructions will be provided dynamically or are implicit in the role for this specific pattern
    # The pure agent isn't used for the parallel execution flow in the main script, but we keep it for reference or fallback.
)

def execute_parallel(plan_data):
    """
    Executes the plan steps in parallel using the agent's tools.
    """
    try:
        if isinstance(plan_data, str):
            clean_json = plan_data.replace("```json", "").replace("```", "").strip()
            plan = json.loads(clean_json)
        else:
            plan = plan_data
    except json.JSONDecodeError:
        return f"Error decoding plan JSON: {plan_data}"

    steps = plan.get("steps", [])
    results = []
    
    # Map tool names to tool instances
    tool_map = {tool.name: tool for tool in executor.tools}

    with ThreadPoolExecutor() as pool:
        future_to_step = {}
        for step in steps:
            tool_name = step.get("action")
            tool_input = step.get("input", {})
            
            if tool_name in tool_map:
                tool_instance = tool_map[tool_name]
                
                # Dynamic argument handling
                kwargs = tool_input if isinstance(tool_input, dict) else {}
                args = [tool_input] if not isinstance(tool_input, dict) else []
                
                future = pool.submit(tool_instance.run, *args, **kwargs)
                future_to_step[future] = step
            else:
                results.append({"step": step, "error": f"Tool {tool_name} not found"})
        
        for future in as_completed(future_to_step):
            step = future_to_step[future]
            try:
                res = future.result()
                results.append({"step": step, "result": res})
            except Exception as e:
                results.append({"step": step, "error": str(e)})
                
    return results

