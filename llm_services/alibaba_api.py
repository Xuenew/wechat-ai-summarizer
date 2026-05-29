from openai import OpenAI
from .base import BaseLLM
import config
import base64
import os

class AlibabaLLM(BaseLLM):
    def __init__(self):
        self.client = OpenAI(api_key=config.ALIBABA_API_KEY, base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")
        self.system_prompt = "你是一个高效的微信消息整理专家。请结构化总结聊天记录，提炼核心要点和待办事项，语言简练。"

    def analyze_text(self, text: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model="qwen-turbo", # 文本模型
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": f"请总结以下聊天记录：\n\n{text}"},
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"【解析失败】阿里大模型报错: {e}"

    def analyze_image(self, file_path: str) -> str:
        try:
            if not os.path.exists(file_path): return "未找到图片"
            with open(file_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')

            response = self.client.chat.completions.create(
                model="qwen-vl-plus", # 视觉模型
                messages=[
                    {"role": "user", "content": [
                        {
                            "type": "text",
                            "text": "请详细描述这张图片的核心内容。如果是一张包含文字的截图（如歌单、通知、长图、聊天记录），请务必提取出里面的关键文字内容、名单或核心数据。输出请尽量结构化，不要说废话。"
                        },
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                    ]}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"图片解析失败: {e}"