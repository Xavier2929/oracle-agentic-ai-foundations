from openai import OpenAI
from dotenv import load_dotenv
import os 
load_dotenv(override=True)

if os.getenv("OPENAI_API_KEY"):
    print('api key found')
else:
    print('api key not found')
    raise TypeError('api error cannot be found')

client = OpenAI()
response = client.responses.create(
    model = 'gpt-4.1',
    input = "Explain what an AI agent is in one paragraph.",
    tools = [{"type": "web_search"}]
)

print(response.output_text)
print("-"*60)
response_2 = client.responses.create(
    model= 'gpt-4.1',
    input = "what are some easy to build projects for beginner agentic ai developers , name 3 that does have a good use in the real world, and add the web source for each one",
    tools = [{"type":"web_search"}],
    previous_response_id=  response.id
)
print(response_2.output_text)