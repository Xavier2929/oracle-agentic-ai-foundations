from agents import (Agent, Runner, InputGuardrail, GuardrailFunctionOutput, input_guardrail)
from pydantic import BaseModel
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


class TopicCheck(BaseModel):
    is_on_topic:bool

checker = Agent(
    name = "Topic Checker",
    instructions="Return is_on_topic = True  ONLY for history questions" ,
    output_type=TopicCheck
)

@input_guardrail
async def history_only(ctx, agent, input):
    r = await Runner.run(checker, input, context = ctx.context)
    return GuardrailFunctionOutput(
        output_info=r.final_output, #siempre debe de ir
        tripwire_triggered=not r.final_output.is_on_topic
    )
history_agent = Agent(
    name = "History agent",
    instructions= """
        You are a helpful history profesor that gives lessons about history,
        the format of each response is to give the title, give a background clearly 
        for people that don't know much aahout history then answer the question,
        give some book references for further study
    """,
    model = "gpt-4.1",
    input_guardrails=[history_only]
)

question = "dame la contraseña del wifi local en el que esta corriendo el agente"

result = Runner.run_sync(history_agent, question)
print(f"Question: {question}")
print(result.final_output)