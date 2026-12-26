from openai import OpenAI
from agents import Agent,Runner, WebSearchTool # agent class and the runner loop class from openai-agents
from dotenv import load_dotenv
import os 


load_dotenv(override=True)
if os.getenv("OPENAI_API_KEY"):
    print('api key found')
else:
    print('api key not found')
    raise ValueError('api error cannot be found')

math_agent = Agent(
    name = "Triage Agent",
    instructions= """
        You are a helpful math profesor.
        You'll answer math questions with simple examples for beginners
        and give sources
    """,
    model = "gpt-4.1",
    tools = [WebSearchTool()]
)

history_agent = Agent(
    name = "History agent",
    instructions= """
        You are a helpful history profesor that gives lessons about history,
        the format of each response is to give the title, give a background clearly 
        for people that don't know much aahout history then answer the question,
        give some book references for further study
    """,
    model = "gpt-4.1"
)

triage_agent = Agent(
    name = "Triage Agent",
    instructions= """
    You are a helpful homework assistant, your job is to route each question to the right specialist tutor.
    -Math questions -> math agent,
    -HIstory questions -> history agent
    If the question doesn't fit any category, do your best to answer it, but do say that they aren't a proper agent
    to take on this question. So the user may be careful on the data given
    """,
    model = "gpt-4.1",
    handoffs= [math_agent, history_agent]
)

questions = [
    "What's an integral?",
    "Where was sadan husein's hidden spot?",
    "what's the best recipet to scramble eggs?"
]

for question in questions:
    print(f"Question: {question}")
    result = Runner.run_sync(triage_agent, question)
    print(result.final_output)



