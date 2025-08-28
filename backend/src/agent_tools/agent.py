from pydantic_ai import Agent, RunContext
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider
from dataclasses import dataclass
import re
from fastapi import HTTPException
from dotenv import load_dotenv
import os
from .database import fetch_order_status

load_dotenv()

@dataclass
class Deps:
    pass

provider = GoogleProvider(api_key="AIzaSyBqgcbuSAMspGPmP8RcP4FfKjKrWqHudAE")
model = GoogleModel("gemini-2.5-flash-lite", provider=provider)

agent = Agent(
    model=model,
    deps_type=Deps,
    system_prompt=(
        "You are a customer service agent for an e-commerce platform. "
        "For order tracking, extract the order number from the query and "
        "use the track_order tool."
    ),
)

@agent.tool
async def track_order(ctx: RunContext[Deps], order_number: str) -> str:
    try:
        order_data = await fetch_order_status(order_number)
        return (
            f"📦 Order #{order_data['order_id']} is currently '{order_data['status']}'.\n"
            f"Tracking Number: {order_data['tracking_number']}\n"
            f"Order Date: {order_data['order_date']}"
        )
    except HTTPException as e:
        return f"Error: {e.detail}"

async def process_query(query: str) -> str:
    order_number_match = re.search(r'\b(order|number|id)?\s*#?(\d+)\b', query, re.IGNORECASE)
    order_number = order_number_match.group(2) if order_number_match else None

    if not order_number:
        return "Please provide a valid order number to track your order."

    try:
        result = await agent.run(query, deps=Deps())
        return str(result) if result else "No response generated."
    except Exception as e:
        return f"Error processing query: {str(e)}"
