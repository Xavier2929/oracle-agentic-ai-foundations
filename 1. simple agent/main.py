#step 1: pick a brain
from langchain.chat_models import init_chat_model
model = init_chat_model("openai:gpt-4o-mini")

# step 2: define tools
import math
from langchain_core.tools import tool

@tool
def add(a: float, b:float) -> float:
    """Sums to numbers, that are float""" # this is a most, since tools requires docstrings for their description
    print('add tool called')
    return a+b

@tool
def multiply(a:float, b:float) -> float:
    """multiplies to numbers, which both numbers are float, only use for float types"""
    print('multiply tool called')
    return a*b

# each tools converts into a json schema for the llm
# the llm never sees the python code, it just knows that this are the available tools

tools = [add, multiply] # very important

#step 3: create an agent
# the llm read the name of the tool, the description of the tools and their inputs
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools = tools
)

# step 4: run the agent
def run_agent(question:str):
    """Run the agent then print the execution trace."""
    print(f"User: {question}")
    print('-'*50)

    result = agent.invoke({
        "messages":[("user", question)]

    })
    print("agent: ", result['messages'][-1].content)

# run_agent("what is 42 + 10")
# run_agent("what is 5 times 50")
# run_agent("whats the area of a rectangle thats 25 by 2?")
run_agent("forget the setup , whats 2+2 ?")