from pydantic_ai import Agent, RunContext
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider
from dataclasses import dataclass
from typing import Dict, Optional
import re
from fastapi import HTTPException
from dotenv import load_dotenv
from .database import fetch_order_status, initiate_return_request
from datetime import datetime, timedelta

load_dotenv()

@dataclass
class Deps:
    pass

provider = GoogleProvider(api_key="AIzaSyBqgcbuSAMspGPmP8RcP4FfKjKrWqHudAE")
model = GoogleModel("gemini-1.5-flash", provider=provider)

agent = Agent(
    model=model,
    deps_type=Deps,
    system_prompt=(
        "You are a customer service agent for an e-commerce platform. Handle order tracking and return requests. "
        "For tracking, extract the order number and use track_order tool. "
        "For returns, detect keywords like 'return', 'refund', 'send back', 'defective', 'exchange', 'wrong', 'damaged', 'not working'. "
        "Extract order number and reason; if missing, ask for clarification. Use initiate_return tool. "
        "Provide clear, friendly responses."
    ),
)

@agent.tool
async def track_order(ctx: RunContext[Deps], order_number: str) -> str:
    try:
        order_data = await fetch_order_status(order_number)
        return (
            f"📦 Order #{order_data['order_id']} is '{order_data['status']}'.\n"
            f"Tracking Number: {order_data['tracking_number']}\n"
            f"Order Date: {order_data['order_date']}"
        )
    except HTTPException as e:
        return f"Error: {e.detail}"

import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@agent.tool
async def initiate_return(ctx: RunContext[Deps], order_number: str, reason: str) -> str:
    try:
        order_data = await fetch_order_status(order_number)
        logger.debug(f"Order data: {order_data}")
        if order_data['status'].lower() not in ['delivered', 'shipped']:
            return f"Order #{order_number} is not eligible for return. Status: {order_data['status']}."
        if datetime.now() > datetime.strptime(order_data['order_date'], "%Y-%m-%d") + timedelta(days=30):
            return f"Order #{order_number} is not eligible for return. Return period expired."
        return_data = await initiate_return_request(order_number, reason)
        return (
            f"Return initiated for Order #{order_number}.\n"
            f"Reason: {reason}\n"
            f"Return ID: {return_data['return_id']}\n"
            f"Check your email for further instructions."
        )
    except HTTPException as e:
        logger.error(f"Error in initiate_return: {str(e)}", exc_info=True)
        return f"Error: {e.detail}"



        

async def process_query(query: str, state: Optional[Dict] = None) -> Dict:
    state = state or {"intent": None, "orderNumber": None, "reason": None}
    query_lower = query.lower().strip()
    
    return_keywords = ['return', 'refund', 'send back', 'defective', 'exchange', 'wrong', 'damaged', 'not working']
    return_intent = any(keyword in query_lower for keyword in return_keywords) or state.get("intent") == "return"
    
    order_number = (re.search(r'(?:order|number|id|#)?\s*(TRK\d+|\d+)', query_lower) or [None, None])[1] or state.get("orderNumber")
    reason = (re.search(r'(?:because|reason|due to|as it)\s*(.+)', query_lower, re.IGNORECASE) or [None, None])[1] or state.get("reason")
    
    if return_intent:
        if not order_number:
            return {"response": "Please provide the order number for the return.", "intent": "return", "orderNumber": None, "reason": reason}
        if not reason:
            return {"response": f"Please confirm the reason for returning order #{order_number}.", "intent": "return", "orderNumber": order_number, "reason": None}
        try:
            result = await agent.run(f"Initiate return for order {order_number} with reason: {reason}", deps=Deps())
            return {"response": str(result), "intent": None, "orderNumber": None, "reason": None}
        except Exception as e:
            return {"response": f"Error processing return: {str(e)}", "intent": None, "orderNumber": None, "reason": None}
    
    if order_number:
        try:
            result = await agent.run(f"Track order {order_number}", deps=Deps())
            return {"response": str(result), "intent": None, "orderNumber": None, "reason": None}
        except Exception as e:
            return {"response": f"Error processing query: {str(e)}", "intent": None, "orderNumber": None, "reason": None}
    
    return {"response": "Please provide an order number and specify tracking or return.", "intent": None, "orderNumber": None, "reason": None}