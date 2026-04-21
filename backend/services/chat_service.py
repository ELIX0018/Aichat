import httpx
from typing import Dict, Any, AsyncGenerator
from utils.crypto import decrypt

class ChatService:
    @staticmethod
    async def chat_completion(encrypted_data: str) -> AsyncGenerator[Dict[str, Any], None]:
        try:
            data = decrypt(encrypted_data)
            api_key = data.get('api_key')
            api_base = data.get('api_base', '').rstrip('/')
            model = data.get('model', 'gpt-3.5-turbo')
            messages = data.get('messages', [])
            stream = data.get('stream', True)
            
            if not api_key:
                yield {"error": "API密钥未提供"}
                return
            
            if not api_base:
                yield {"error": "API链接未提供"}
                return
            
            url = f"{api_base}/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model,
                "messages": messages,
                "stream": stream
            }
            
            async with httpx.AsyncClient(timeout=120.0) as client:
                if stream:
                    async with client.stream("POST", url, headers=headers, json=payload) as response:
                        if response.status_code != 200:
                            error_text = await response.aread()
                            yield {"error": f"API请求失败: {response.status_code} - {error_text.decode()}"}
                            return
                        
                        async for line in response.aiter_lines():
                            if line.startswith("data: "):
                                data_str = line[6:]
                                if data_str == "[DONE]":
                                    yield {"done": True}
                                    break
                                try:
                                    chunk = eval(data_str)
                                    if "choices" in chunk and len(chunk["choices"]) > 0:
                                        delta = chunk["choices"][0].get("delta", {})
                                        content = delta.get("content", "")
                                        if content:
                                            yield {"content": content}
                                except:
                                    continue
                else:
                    response = await client.post(url, headers=headers, json=payload)
                    if response.status_code != 200:
                        yield {"error": f"API请求失败: {response.status_code} - {response.text}"}
                        return
                    
                    result = response.json()
                    if "choices" in result and len(result["choices"]) > 0:
                        content = result["choices"][0].get("message", {}).get("content", "")
                        yield {"content": content}
                        yield {"done": True}
                    else:
                        yield {"error": "API响应格式错误"}
                        
        except Exception as e:
            yield {"error": f"处理请求时出错: {str(e)}"}
