from pydantic_ai import Agent, RunContext
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider
from dataclasses import dataclass
from typing import Dict, Optional
import re
from fastapi import HTTPException
from dotenv import load_dotenv
from .database import fetch_order_status, initiate_return_request
from .rag_policy import get_relevant_policies
from datetime import datetime, timedelta

load_dotenv()

@dataclass
class Deps:
    pass

provider = GoogleProvider(api_key="AIzaSyAhfiwiQdHO0eO3l6FhNSfG5Rf6ZU1JU_g")
model = GoogleModel("gemini-2.5-flash", provider=provider)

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

        # Check if order status is eligible for return
        if order_data['status'].lower() not in ['delivered', 'shipped']:
            return f"Order #{order_number} is not eligible for return. Status: {order_data['status']}."

        # Check if return period is valid (within 30 days)
        if datetime.now() > datetime.strptime(order_data['order_date'], "%Y-%m-%d") + timedelta(days=30):
            return f"Order #{order_number} is not eligible for return. Return period expired."

        # Fetch relevant policies based on the reason
        policies = get_relevant_policies(reason, k=3)
        logger.debug(f"Relevant policies: {policies}")

        
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")
        print(reason)
        print(policies)
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")
        print("#########################################################################################")


        decision_prompt = (
            f"Return Reason: {reason}\n"
            f"Relevant Policies: {policies}\n\n"
            "Decide in exactly one word: Eligible or Ineligible."
        )
        llm_decision = await agent.run(decision_prompt, deps=Deps())
        print("#####################################################################")
        print("**********************************************************************************")
        print("**********************************************************************************")
        print("**********************************************************************************")
        print("**********************************************************************************")
        print("**********************************************************************************")
        print("**********************************************************************************")
        print("**********************************************************************************")
        print("**********************************************************************************")

        print("LLM RESPONSE ===", str(llm_decision))

        if "Ineligible" in str(llm_decision):
            return (
                f"Sorry, your return for Order #{order_number} cannot be processed.\n"
                f"Reason: {reason}\n"
                f"Relevant Policies: {', '.join(policies)}"
            )
            
        else:
            # If eligible, initiate the return
            return_data = await initiate_return_request(order_number, reason)
            return (
                f"Return initiated for Order #{order_number}.\n"
                f"Reason: {reason}\n"
                f"Return ID: {return_data['return_id']}\n"
                f"Check your email for further instructions.\n"
                f"Relevant Policies: {', '.join(policies)}"
            )
    except HTTPException as e:
        logger.error(f"Error in initiate_return: {str(e)}", exc_info=True)
        return f"Error: {e.detail}"
    except Exception as e:
        logger.error(f"Unexpected error in initiate_return: {str(e)}", exc_info=True)
        return f"Error processing return: {str(e)}"




async def process_query(query: str, state: Optional[Dict] = None) -> Dict:
    state = state or {"intent": None, "orderNumber": None, "reason": None}
    query_lower = query.lower().strip()

    # Extract order number (numeric or TRKxxxx format)
    order_number = (re.search(r'(?:order|number|id|#)?\s*(TRK\d+|\d+)', query_lower) or [None, None])[1] or state.get("orderNumber")
    
    # Extract reason (if explicitly mentioned)
    reason = (re.search(r'(?:because|reason|due to|as it)\s*(.+)', query_lower, re.IGNORECASE) or [None, None])[1] or state.get("reason")

    if not order_number:
        return {"response": "Please provide the order number.", "intent": None, "orderNumber": None, "reason": reason}

    # If reason exists, assume it's a return
    if reason:
        try:
            result = await agent.run(f"Initiate return for order {order_number} with reason: {reason}", deps=Deps())
            return {"response": str(result), "intent": None, "orderNumber": None, "reason": None}
        except Exception as e:
            return {"response": f"Error processing return: {str(e)}", "intent": None, "orderNumber": None, "reason": None}

    # Otherwise, treat as tracking request
    try:
        result = await agent.run(f"Track order {order_number}", deps=Deps())
        return {"response": str(result), "intent": None, "orderNumber": None, "reason": None}
    except Exception as e:
        return {"response": f"Error processing query: {str(e)}", "intent": None, "orderNumber": None, "reason": None}