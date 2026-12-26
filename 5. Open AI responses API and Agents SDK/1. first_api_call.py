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
    input = "Explain what an AI agent is in one paragraph."
)
print(response.output_text)
print("*" * 60)
# conversation chaining with responses api
response_2 = client.responses.create(
    model = 'gpt-4.1',
    input = "then is it possible to make a hybrid agent that optimizes solutions with a genetic algorithm?, give me 3 simple examples",
    previous_response_id = response.id # <--- chain the conversation

)
print(response_2.output_text)