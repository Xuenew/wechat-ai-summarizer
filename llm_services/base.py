class BaseLLM:
    def analyze_text(self, text: str) -> str:
        raise NotImplementedError("文本解析方法未实现")

    def analyze_image(self, file_path: str) -> str:
        raise NotImplementedError("图片解析方法未实现")