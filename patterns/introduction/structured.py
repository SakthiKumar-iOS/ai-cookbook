import os
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define repsonse format in pydantic model

class CalendarEvent(BaseModel):
    name: str
    date: str
    participants: list[str]

# call the model

completion = client.chat.completions.parse(
    model="gpt-6-luna",
    messages=[
        {"role": "system", "content": "Extract the event information"},
        {
            "role": "user",
            "content": "Alice, Sakthi and Bob are going to a science fair.",
        }
    ],
    response_format=CalendarEvent,
)

# Parse the response

event = completion.choices[0].message.parsed
print(completion.choices[0].message.parsed)
print(event.name)
print(event.date)
print(event.participants)