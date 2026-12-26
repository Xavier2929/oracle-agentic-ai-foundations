"""
This brings together stuff like:
multiple agents with handoffs
custom function tools
input guardrails
hosted tools - WebSearchTool
Structured output with Pydantic


Architecture :
User -> Triage Agent -> Order Status (with lookup_order tool)
                     -> Refund Agent(with process_refund tool)
                     -> FAQ Agent (with web search)
"""

from dotenv import load_dotenv
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
load_dotenv(override=True)
import asyncio
from pydantic import BaseModel
from agents import(
    Agent, 
    Runner,
    function_tool,
    InputGuardrail,
    ToolGuardrailFunctionOutput,
    GuardrailFunctionOutput,
    input_guardrail,
    WebSearchTool
)

#Part 1: Define custom tools

#simulated orders
ORDERS_DB = {
    "ORD-001": {"item":"wireless headphones","status":"Shipped", "eta":"March 22"},
    "ORD-002": {"item":"Python programming book","status":"Delivered", "eta":"March 18"},
    "ORD-003" :{"item":"USB-C Cable 3 pack","status":"Processing", "eta":"March 25"},
}

@function_tool
def lookup_order(order_id:str) -> str:
    """Look up the status of a customer order by order ID"""
    order = ORDERS_DB.get(order_id.upper())
    if order:
        return(
            f"Order:{order_id.upper()}: \n"
            f"Item: {order["item"]}\n"
            f"Status: {order['status']}\n"
            f"Estimated Arrival: {order['eta']}"
        )
    return f"Order {order_id} not found, Please check the order ID and try again"

@function_tool
def process_refund(order_id:str, reason:str)-> str:
    """Process a refund request for a given order ID with a reason."""
    order = ORDERS_DB.get(order_id.upper())
    if not order:
        return f"Cannot process refund: order {order_id} not found"
    if order['status'] == "Processing":
        return f"Refund for order {order_id} cannot be processed - order hasn't shipped yet. It can be cancelled instead"
    return(
        f"Refund initiated for order {order_id}\n"
        f"Item: {order['item']}\n"
        f"Reason: {reason}"
        f"Refund amount will be created within 5-7 business days"
    )


# Part 2 : define guardrails

class SupportCheck(BaseModel):
    is_support_question:bool
    reasoning:str

guardrail_checker = Agent(
    name="Support Topic Checker",
    instructions="""Determine if the user's message is a customer support question.
    Valid topics: order status, refunds, returns, product questions, shipping, FAQ.
    Invalid topics: personal advice, jokes, coding help, unrelated conversations.
    Return is_support_question = True ONLY for customer support topics.
    """,
    output_type = SupportCheck,
    model = 'gpt-4.1'

)

@input_guardrail
async def support_only(ctx, agent, input):
    """Only allow customer support questions"""
    
    result = await Runner.run(guardrail_checker, input, context = ctx.context)
    final = result.final_output_as(SupportCheck)

    return GuardrailFunctionOutput(
        output_info = {"reasoning":final.reasoning},
        tripwire_triggered=not final.is_support_question
        )


# part 3 define specialist agent


order_angent  = Agent(
    name = "order status agent",
    instructions="""
        You help customers check their order status.
        use the lookup_order tool to find order information.
        If the customer doesn't provide an order ID, ask for it.
    """,
    tools = [lookup_order],
    handoff_description="Handles questions about order status, shipping, and delivery"
)

refund_agent  = Agent(
    name = "refund agent",
    instructions="""
        Handles refund requests, returns, and cancellations.
        Use the process_refund tool to initiate refunds.
        Always ask for the order ID and reason before processing.
        Be empathetic and helpful.
    """,
    tools = [process_refund],
    handoff_description="Handles refund requests, returns and cancellations."
)

faq_agent  = Agent(
    name = "faq agent",
    instructions="""
        You  answer general customer questions and FAQs.
        Use web search when you need current information.
        Common topics: shipping policies, return windows, product details.
        Be helpful and concise.
        Always use the amamzons FAQ seaction on : https://www.amazon.com/b?ie=UTF8&node=204815148011
    """,
    tools = [WebSearchTool()],
    handoff_description="Handles general product questions and frequently asked questions."
)


#always triage agent at last
triage_agent  = Agent(
    name = "Customer Support Triage",
    instructions="""You are athe front-line customer support agent.
    Your job is to understand the customer's issue and route them to the right specialist:
    
    - Order status, shipping, delivery questions -> order status agent
    -refund requests, returns, cancellations -> refund agent
    - General questions, product info, faq -> faq agent

    Be warm, professional, and route quickly

    """,
    handoffs=[order_angent,refund_agent, faq_agent],
    input_guardrails=[support_only]
)


# part 5: run the system and ask


question = "Tell me a fun fact about amazon  "

result = Runner.run_sync(triage_agent, question)
print(f"Question: {question}")
print(f"Answer: {result.final_output}")
