# AI Operations Assistant

A multi-agent system (Planner, Executor, Verifier) that accepts natural language tasks, performs step-by-step execution using real tools (GitHub, Weather), and validates the results.

## Architecture

The system follows a strict **Planner-Executor-Verifier** architecture:
1.  **Planner Agent**: Uses `GROQ` to convert your request into a structured JSON execution plan.
2.  **Executor Agent**: Runs the plan steps in parallel. It directly calls Python tools for GitHub searches and Weather fetching.
3.  **Verifier Agent**: Reviews the raw execution results and synthesizes a clean, natural language answer for the user.

## Integrated APIs

1.  **GROQ API**: Powers the reasoning core of all agents (Planner, Verifier).
2.  **WeatherAPI (via WeatherAPI.com )**: Fetches real-time weather data for global locations.
3.  **GitHub API**: specific search for repositories, sorting by stars, issues, etc.

## Setup Instructions

1.  **Clone the repository**:
    ```bash
    git clone <repository_url>
    cd ai_ops_assistant
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Setup**:
    -   Rename `.env.example` to `.env`.
    -   Fill in the required keys:
    ```env
    GROQ_API_KEY=your_groq_api_key_here
    WEATHERAPI_API_KEY=your_weatherapi_key_here
    GITHUB_TOKEN=your_github_token_here

    Use WeatherAPI.com for weather data- https://www.weatherapi.com/.
    Use GitHub API for GitHub data.
    Use GROQ API for reasoning.
    ```

## Running the Project

You can run the project in two modes:

### 1. Streamlit UI (Recommended)
This launches a user-friendly interactive interface.
streamlit run app.py

### 2. FastAPI Backend
Run the backend API directly for integration or testing.
uvicorn main:app --reload
The API will run at `http://127.0.0.1:8000`. Documentation available at `http://127.0.0.1:8000/docs`.

## Example Prompts

Here are 3-5 prompts to test the system:

1.  **Weather & Tech**: "What is the weather in San Francisco and find the most popular python machine learning repos on GitHub."
2.  **Travel Planning**: "Get the weather for Tokyo and Paris to help me compare packing needs."
3.  **Code Discovery**: "Find top 3 repositories for 'agentic workflows' and  any 'weather' related repos on GitHub."
4.  **Simple Lookup**: "What is the current temperature in New York?"

## Known Limitations / Tradeoffs

-   **Rate Limits**: The `GitHubTool` is subject to GitHub's public API rate limits (60/hour without token). Adding a `GITHUB_TOKEN` increases this limit.
-   **Weather Data**: The `WeatherTool` relies on the external provider's availability and rate limits.
-   **Complexity Limit**: Extremely complex multi-step reasoning might occasionally hallucinate steps or miss dependencies in the planning phase, though the Verifier step mitigates this risk.
-   **Mocking**: Some specific tool responses might be mocked if API keys are invalid or connectivity issues occur, to prevent app crashes.
