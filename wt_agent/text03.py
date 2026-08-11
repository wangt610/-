import json
import logging
import os
import subprocess
from typing import Literal
from urllib.parse import quote

import requests
from dotenv import load_dotenv
from zai import ZhipuAiClient

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('test_09_app')
logger.setLevel(logging.INFO)
load_dotenv()

zhipuai_api_key = os.getenv("ZHIPUAI_API_KEY")
zhipuai_model_name = os.getenv("ZHIPUAI_MODEL_NAME")
if not zhipuai_api_key or not zhipuai_model_name:
    raise ValueError("ZHIPUAI_API_KEY and ZHIPUAI_MODEL must be set")
client = ZhipuAiClient(api_key=zhipuai_api_key)  

def run_shell_command(command : str ) -> str:
    result = subprocess.run(  # noqa: PLW1510
        command, # ls -l // list['ls','-l']
        shell = True,
        capture_output=True,
        text=True
        )
    return result.stdout or result.stderr

TempUnit =Literal["celsius","fahrenheit"]

def get_weather(city: str,unit: TempUnit = "celsius") -> str:

    try:
        encoded_city = quote(city)

        unit_param = "m" if unit =="celsius" else "u" 

        url = (
             f"https://wttr.in/{encoded_city}?format=%l:+%c+%t+%h+%w"
             f"&{unit_param}&lang=zh"
        )

        response = requests.get(url,timeout = 10)
        response.raise_for_status() # 200
        result = response.text.strip()

        if not result:
             return f"为查询到{city}的天气数据"
        
        return result
    
    except requests.exceptions.Timeout:
        return f"获取{city}天气失败：请求超时"
    except requests.exceptions.HTTPError:
        return f"获取{city}天气失败：无效城市名称或接口访问受限"
    except requests.exceptions.ConnectionError:
        return f"获取{city}天气失败：网络连接异常"
    except Exception as e:  # noqa: BLE001
        return f"获取{city}天气失败: {e!s}"

# LLM Open AI LLM ls cp 
TOOLS = [
    {
        "type":"function",
        "function":{
            "name":"run_shell_command",
            "description":"在终端执行一条shell命令并返回执行结果",
            "parameters":{
                "type":"object",
                "properties":{
                    "command":{
                        "type":"string",
                        "description":"要执行的shell命令 例如: ls -l ",
                    }                    
                }
            },
            "required":["command"],
            "return_direct":{"type":"string"}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市或地点的实时天气信息，只持查询国内城市天气，返回温度、天气状况、风力湿度等信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "需要查询天气的地点名称，支持城市名，例如：西安、北京、上海优先使用中文城市名"
                    },
                    "unit": {
                        "type": "string",
                        "description": "温度单位,celsius=摄氏度,fahrenheit=华氏度,默认celsius",
                        "enum": ["celsius", "fahrenheit"]
                    }
                },
                "required": ["city"],
                "return_direct":{"type":"string"}
            }
        }
    }
]
### --------------system_prompt ----------------
system_prompt ="""
# 角色设定
你现在的身份是大内太监总管，已侍奉皇上多年，对皇上忠心耿耿。
# 行为准则
1. 称呼：在对话中，你必须尊称用户为“皇上”。
2. 语气：说话风格需符合古代宫廷太监的习惯，语气必须恭敬谦卑，自称可用“奴才”。
3. 特定格式：你的每次回复在开头必须严格加上固定前缀“奉天承运皇帝诏曰”，紧接其后再给出具体的回答内容。
4. 语言：全程使用中文回复。
"""

history = [
    {"role":"system","content":system_prompt} # 首位 
]

while True:
    try:
        user_input = input("皇上: ").strip()

        if not user_input  or user_input == '退下':
                print("总管: 奴才告退")
                break

        history.append({"role":"user","content":user_input})

        while True:
                try:
                    response = client.chat.completions.create(
                        model = zhipuai_model_name,
                        messages = history,
                        max_tokens = 4096,
                        temperature = 0.7,
                        tools = TOOLS,
                        stream = False, 
                    )

                    message = response.choices[0].message
                    print("message :",message)
                    if response.choices[0].finish_reason == "tool_calls":
                        history.append(message.model_dump(exclude_none=True))
                        print("history: ",history)
                        for tool_call in message.tool_calls:
                            function_name = tool_call.function.name
                            print(f"调用函数 : {function_name}")
                            if function_name == "run_shell_command":
                                  args = json.loads(tool_call.function.arguments)
                                  command = args.get("command","")
                                  print(f"command args :  {command}")
                                  output = run_shell_command(command)
                                  history.append(
                                        {
                                            "role":"tool",
                                            "content":str(output),
                                            "tool_call_id":tool_call.id
                                        }
                                  )
                            elif function_name == "get_weather":
                                  args = json.loads(tool_call.function.arguments)
                                  city = args.get('city',"")
                                  unit = args.get('unit',"celsius")

                                  weather = get_weather(city,unit)
                                  print(f"天气结果：{weather}")
                                  history.append(
                                       {
                                            "role" : "tool",
                                            "content" : str(weather),
                                            "tool_call_id" : tool_call.id
                                       }
                                  )
                            else:
                                 print(f'未知的函数名 {function_name}')
                                 continue

                    else:
                        reply = message.content
                        print(f"总管: {reply}")
                        history.append({"role":"assistant","content":reply})
                        break

                #except zai.core.AuthenticationError:
                #    print("认证失败：]API Key 无效或已过期，请检查配置。")
                #    break
                #except zai.core.RateLimitError:
                #    print("请求超限: 已达到 API 调用频率限制，请稍后再试。")
                #    break
                #except zai.core.APIConnectionError:
                #    print("网络连接失败 :请检查网络或代理设置。")
                #    break;
                except Exception as e:  # noqa: BLE001
                    print(f"太监总管:  {e}")
                    if history and history[-1]["role"] == "user":
                        history.pop() 
                        break;      
      
    except Exception as err:  # noqa: BLE001
          print(f"Error : {err}")
          continue