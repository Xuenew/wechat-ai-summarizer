from .deepseek_api import DeepSeekLLM
from .alibaba_api import AlibabaLLM
import config


def get_text_model():
    if config.TEXT_MODEL_PROVIDER == "alibaba": return AlibabaLLM()
    return DeepSeekLLM()  # 默认 DeepSeek


def get_vision_model():
    if config.VISION_MODEL_PROVIDER == "deepseek": return DeepSeekLLM()  # 假设未来支持
    return AlibabaLLM()  # 默认阿里
