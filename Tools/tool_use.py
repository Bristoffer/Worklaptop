# Tool use: get the current date and time
# multiple tools, loops and helper functions

from datetime import datetime
from dotenv import load_dotenv
import anthropic
from anthropic.types import Message #type of full reply from Claude

load_dotenv()                      # load the API key from .env FIRST
client = anthropic.Anthropic()     # then create the client, which reads the key

model = "claude-haiku-5-5"

def chat(messages, system=None,tools=None):
    params = {
        "model": model,
        "max_tokens": 1000,
        "messages": messages,
    }
    if tools:
        params["tools"] = tools #params holds the settings you send to Claude: which model, how long the reply can be, and the conversation. 
        #Tools and a system prompt are added only if you provide them.
    if system:
        params["system"] = system
    return client.messages.create(**params)

#saves user message
def add_user_message(messages, message):
    messages.append({
        "role": "user",
        "content": message.content if isinstance(message, Message) else message
    })

#saves an assistant message
def add_assistant_message(messages,message):
    messages.append({
        "role":"assistant",
        "content":message.content if isinstance(message,Message) else message
    })

#picks out text blocks from reply for printing
def text_from_message(message):
    return "\n".join(
        [block.text for block in message.content if block.type == "text"]
    )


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

#--- conversation using the helpers!!!----
messages = []
add_user_message(messages,"What is the exact time, formatted as HH:MM:SS?")

#1st call: question +  tool description
response = chat(messages, tools=[get_current_datetime_schema])
#Save claude whole reply (text block+tool_use block)
add_assistant_message(messages,response)
#find tool request, then run our real function
tool_use = next(b for b in response.content if b.type =="tool_use")
result = get_current_datetime(**tool_use.input)
#save tool result linked to request by its id
add_user_message(messages,[{
    "type": "tool_result",
    "tool_use_id": tool_use.id,
    "content": result,
    "is_error": False
}])

#2nd call: full hsitory + tool description again
final_response = chat(messages, tools  =[get_current_datetime_schema])

print(text_from_message(final_response))