from openai import OpenAI
from .base import BaseLLM
import config

class DeepSeekLLM(BaseLLM):
    def __init__(self):
        self.client = OpenAI(api_key=config.DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")
        # 设定 System Prompt (系统提示词)
        self.system_prompt = """
                你是一个高效的微信消息整理专家。
                请对用户发来的聊天记录进行结构化总结。聊天记录中可能包含[图片描述: xxx]的内容，请将其视为上下文的一部分。

                请严格按照以下 Markdown 格式输出总结，不要说任何多余的开场白：

                ### 📝 讨论主题
                (用一到两句话概括大家在讨论什么核心事件)

                ### 🗣️ 核心观点/关键信息
                (如果记录中包含发言人名字，请按人名或阵营归纳他们的核心观点；如果包含图片内容，请把图片里的关键信息提取出来)
                - **[发言人/信息源]**：[具体观点或信息]
                - **[发言人/信息源]**：[具体观点或信息]

                ### ✅ 待办事项 / 结论
                (如果有具体的任务、时间节点或最终结论，请清晰列出。如果没有，请写“无具体待办”。)
                """

    def analyze_text(self, text: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": f"请总结以下聊天记录：\n\n{text}"},
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"【解析失败】DeepSeek报错: {e}"