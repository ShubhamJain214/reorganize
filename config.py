from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:1234/v1", ## local url, port
    api_key="dummy" ## not required
)

model="<model>" ## local running model 