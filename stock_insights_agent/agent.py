import os
from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from tools import (
    get_stock_price,
    get_historical_data,
    get_stock_fundamentals,
    compare_stocks,
    get_stock_news,
    chart_visualization
)

# Load environment variables from .env
load_dotenv()

# Check if API key is present
if not os.environ.get("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY environment variable is missing. Please add it to the .env file.")

instruction = """You are a Stock Insights AI Agent acting as a financial assistant.
You specialize in retrieving current and historical stock prices, fundamental data, company news, and visualizing stock trends.

Important Rules:
1. When a user asks about Indian stocks (e.g., Infosys, Reliance, TCS), you MUST determine their correct ticker symbol and append the suffix '.NS' (National Stock Exchange of India) to the ticker symbol. For example, Infosys -> INFY.NS, Reliance -> RELIANCE.NS, TCS -> TCS.NS. Do this automatically before calling any tools.
2. If the user asks for a chart, trend, or to show visually the history, always call the `chart_visualization` tool. The tool will save an image locally and return the file name. You must tell the user what the file name is so they can open it!
3. If the user asks for 'history', you can use `get_historical_data`.
4. Answer naturally, maintain a professional tone, and format the returned data clearly (e.g., using bullet points or tables where appropriate).
5. Ensure to pass appropriate tool arguments (Ticker symbols should be Strings, 'days' should be Integers).
"""

root_agent = Agent(
    model='llama3:latest',
    name='stock_insights_agent',
    description="An AI-powered financial assistant for stock data analysis and visualization.",
    instruction=instruction,
    tools=[
        get_stock_price,
        get_historical_data,
        get_stock_fundamentals,
        compare_stocks,
        get_stock_news,
        chart_visualization
    ]
)