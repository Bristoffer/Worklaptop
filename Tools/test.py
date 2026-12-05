#activate env: C:\venvs\build_with_claude\Scripts\Activate.ps1
import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()
response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=50,
    messages=[{"role": "user", "content": "Say hi"}],
)
print(response.content[0].text)