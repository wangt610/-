import os
from dotenv import load_dotenv
from zai import ZhipuAiClient

load_dotenv()

client = ZhipuAiClient(
    api_key=os.environ.get('ZHIPUAI_API_KEY'))

message = [{
    "role": "system", "content": "You are a helpful assistant."
}]

while True:
    try:
        user_input = input("你：").strip()
        message.append({ "role": "user", "content": user_input})
        response = client.chat.completions.create(
        model=os.environ.get('ZHIPUAI_MODEL_NAME'), 
        messages=message,
        stream=True,
        max_tokens= 2000
         )
        reply =  ""
        for chunk in  response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                reply+=content
                print(content,end = " ")
        print(f"ai reply : {reply}")

        #print("Response:", response.choices[0].message.content)
    except Exception as e:
        print(f"Error: {e}")
        print(f"Error type: {type(e)}")