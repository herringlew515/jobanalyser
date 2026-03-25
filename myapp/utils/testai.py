import os
from openai import OpenAI


class AIImageAnalyzer:
    def __init__(self, api_key=None, base_url="https://api.siliconflow.cn/v1"):
        """
        初始化 AIImageAnalyzer 类
        :param api_key: API 密钥（可直接传入或从环境变量 SILICONFLOW_API_KEY 中读取）
        :param base_url: API 服务器地址（默认使用 SiliconFlow）
        """
        self.api_key = api_key or os.getenv("SILICONFLOW_API_KEY")
        if not self.api_key:
            raise ValueError("请设置环境变量 SILICONFLOW_API_KEY 或传入 API Key")
        self.client = OpenAI(api_key=self.api_key, base_url=base_url)

    def analyze_image(self, base64_string, prompt="介绍图像", stream=False):
        """
        使用传入的 Base64 字符串调用 AI 进行图像分析
        :param base64_string: 纯 Base64 编码的图片数据（不包含 'data:image/png;base64,' 头部）
        :param prompt: 对 AI 的文本提示（默认 "介绍图像"）
        :param stream: 是否使用流式输出（True 为逐块输出，否则一次性返回完整结果）
        :return: AI 返回的分析文本
        """
        if not base64_string:
            raise ValueError("Base64 数据不能为空")

        # 拼接完整的 Base64 数据格式
        image_data = f"data:image/png;base64,{base64_string}"

        response = self.client.chat.completions.create(
            model="Qwen/Qwen2-VL-72B-Instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": image_data},
                        {"type": "text", "text": prompt}
                    ]
                }
            ],
            stream=stream
        )

        if stream:
            # 流式输出模式：逐块打印并累加返回结果
            result = ""
            for chunk in response:
                chunk_message = chunk.choices[0].delta.content
                result += chunk_message
                print(chunk_message, end='', flush=True)
            return result
        else:
            # 非流式模式：直接返回完整文本
            return response.choices[0].message.content


# ========== 示例调用 ==========
if __name__ == "__main__":
    # 示例：这里直接提供一个 Base64 字符串（注意：需要替换为实际 Base64 数据）
    base64_string = "iVBORw0KGgoAAAANSUhEUgAA..."  # 此处为示例数据
    analyzer = AIImageAnalyzer()
    result = analyzer.analyze_image(base64_string, prompt="请介绍这张图片的内容", stream=False)
    print("\nAI 分析结果：", result)
