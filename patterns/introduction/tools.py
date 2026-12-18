import json
from json import tool
import os
from dotenv import load_dotenv
import requests

from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define the tool (function) that we want to call


def get_weather(latitude, longitude):
    """Get the current weather for a given latitude and longitude."""
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
    response = requests.get(url)
    data = response.json()
    return data["current"]


# Step 1: Call model with get_weather tool defined

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a given latitude and longitude in celsius.",
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {
                        "type": "number",
                    },
                    "longitude": {
                        "type": "number",
                    },
                },
                "required": ["latitude", "longitude"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    }
]

system_prompt = "You are a helpful assistant that provides weather information."

messages = [
    {"role": "system", "content": system_prompt},
    {
        "role": "user",
        "content": "What is the current weather in Madurai City?",
    },
]

completion = client.chat.completions.create(
    model="gpt-6-luna",
    messages=messages,
    tools=tools,
    reasoning_effort="none"
)

# Step 2: Parse the response and call the tool

completion.model_dump()

# Step 3: Call the tool and get the weather information


def call_function(name, args):
    if name == "get_weather":
        return get_weather(**args)
    else:
        raise ValueError(f"Unknown function: {name}")


for tool_call in completion.choices[0].message.tool_calls:
    tool_name = tool_call.function.name
    tool_args = json.loads(tool_call.function.arguments)
    messages.append(completion.choices[0].message)

    result = call_function(tool_name, tool_args)
    messages.append(
        {"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)}
    )

# Step 4: Supply the tool response back to the model and get the final answer


class WeatherResponse(BaseModel):
    temperature: float = Field(
        description="Current temperature in Celsius for the given location"
    )
    response: str = Field(
        description="A natural language response from the model summarizing the weather information"
    )


completion_2 = client.chat.completions.parse(
    model="gpt-6-luna",
    messages=messages,
    tools=tools,
    response_format=WeatherResponse,
    reasoning_effort="none"
)

# Step 5: check the model response

final_response = completion_2.choices[0].message.parsed
print(final_response.temperature)
print(final_response.response)
