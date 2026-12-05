# Tool use: get the current date and time
# One tool only! With no helper functions and loops!s

from datetime import datetime
from dotenv import load_dotenv
import anthropic

load_dotenv()                      # load the API key from .env FIRST
client = anthropic.Anthropic()     # then create the client, which reads the key

model = "claude-haiku-5-5"


# The real function: this runs on OUR side, Claude never sees it
def get_current_datetime(date_format="%Y-%m-%d %H:%M:%S"):
    if not date_format:
        raise ValueError("date_format cannot be empty")
    return datetime.now().strftime(date_format)


# How we tell Claude the tool exists, and what inputs it takes
get_current_datetime_schema = {
    "name": "get_current_datetime",
    "description": "Returns the current date and time in the wanted format",
    "input_schema": {
        "type": "object",
        "properties": {
            "date_format": {
                "type": "string",
                "description": "A string specifying the format of returned data. Uses Python's strftime format codes.",
                "default": "%Y-%m-%d %H:%M:%S"
            }
        },
        "required": []
    }
}


# Start the conversation with the user's question
messages = []
messages.append({
    "role": "user",
    "content": "What is the exact time, formatted as HH:MM:SS?"
})

# Send the question AND the tool description to Claude
response = client.messages.create(
    model=model,
    max_tokens=1024,
    messages=messages,
    tools=[get_current_datetime_schema],   # the schema, not the function
)

# Save Claude's WHOLE reply (text block + tool_use block) in the history,
# so we can later send the tool result back and Claude finds its own request
messages.append({
    "role": "assistant",
    "content": response.content
})

#find tool request, then run function
tool_use = next(b for b in response.content if b.type == "tool_use")
result = get_current_datetime(**tool_use.input)

#save the tool result
messages.append ({
"role": "user",
"content": [{
    "type": "tool_result",
    "tool_use_id": tool_use.id,
    "content": result,
    "is_error": False
}]
})

#Second API call with full history
final_response= client.messages.create(
    model = model,
    max_tokens = 1000,
    messages = messages,
    tools =[get_current_datetime_schema]
)

print("".join(b.text for b in final_response.content if b.type == "text"))