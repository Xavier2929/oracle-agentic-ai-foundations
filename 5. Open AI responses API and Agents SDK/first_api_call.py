from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)

if load_dotenv("OPENAI_API_KEY"):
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