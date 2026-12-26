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

agent = Agent(
    name = "parental control agent",
    instructions = "your role is to search given roblox games, and check if it's apropiate for under age players, format: tell me if theirs any danger of the given game and what to look out for",
    model =  'gpt-4.1',
    tools=  [WebSearchTool()]
)

result = Runner.run_sync(agent, "can you search the roblox game named A broken dream? ")
print(result.final_output)