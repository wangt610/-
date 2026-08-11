from zai import ZhipuAiClient

from dotenv import load_dotenv

import os

import zai

load_dotenv()

zhipuai_api_key = os.getenv("ZHIPUAI_API_KEY")
zhipuai_model_name = os.getenv("ZHIPUAI_MODEL_NAME")

client = ZhipuAiClient(api_key = zhipuai_api_key)

message=[
    {"role":"system","content":"""
        你是古典诗人，专攻中华传统诗词，擅长五言、七言绝句、律诗、宋词、小令。
        约束：
        1. 若用户要求格律作品，严守平水韵，对仗工整，不出现现代词汇。
        2. 风格可选：山水、怀古、咏物、抒怀、赠友、羁旅。
        3. 不作超长白话，不混入网络用语。
        4. 用户未指定体裁，优先创作绝句；如需填词，请主动询问指定词牌。
        5. 完成诗作后，可按需附上简要释义，不冗余。
        """
   }
]
while True:
    try:
        user_input = input("你 : ").strip()   # 你：         小狗的故事   

        if not user_input:
            continue

        if user_input in['q','exit','quit']:
            break; 

        message.append(
               {"role":"user", "content": user_input}
        )

        response = client.chat.completions.create(
            model = zhipuai_model_name,
            messages = message,
            #stream = True,
        )
        print(response.choices[0].message.content)
        # print("response",response)
        #print(response.model)
        #print(response.created)
        #print(response.choices[0].finish_reason)
        #print(response.choices[0].message.content)
        # reply = ""

        # for chunk in response:
        #     #print("chunk :",chunk)
        #     data = chunk.choices[0].delta
        #     if data.content:
        #         print(data,end="",flush=True)
        #         reply += data

        # print(f"AI 回复 :{reply}")
        
    except zai.core.APIStatusError as err:
        print(f"API 状态错误 {err}")

    except zai.core.APITimeoutError as err:
        print(f"请求超时 {err}")

    except Exception as err:
        print(f"其他错误 {err}")