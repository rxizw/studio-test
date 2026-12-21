import os

import httpx


_MAX_PASSAGES = 5
_MAX_PASSAGE_CHARS = 6000


def _parse_passages(data):
    docs = data.get("documents") if isinstance(data, dict) else data
    if not isinstance(docs, list):
        raise ValueError("知识库响应格式异常")

    passages = []
    for doc in docs[:_MAX_PASSAGES]:
        if not isinstance(doc, dict):
            raise ValueError("知识库文档格式异常")
        item = doc["content"] if isinstance(doc.get("content"), dict) else doc
        text = item.get("content")
        title = item.get("title") or doc.get("title") or doc.get("filename")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("知识库正文格式异常")
        filename = title.strip() if isinstance(title, str) else ""
        passages.append(
            {
                "content": text.strip()[:_MAX_PASSAGE_CHARS],
                "filename": filename,
            }
        )
    return passages


async def search_knowledge_base(question: str) -> dict:
    """检索已接入的远端知识库，返回带原始文件名的相关正文片段。"""
    if not isinstance(question, str) or not question.strip():
        return {"status": "invalid_question", "message": "检索问题不能为空"}
    question = question.strip()
    if len(question) > 4000:
        return {"status": "invalid_question", "message": "检索问题过长"}

    base = os.getenv("KNOWLEDGE_BASE_URL", "").strip()
    token = os.getenv("KNOWLEDGE_BEARER_TOKEN", "").strip()
    if not base or not token:
        return {
            "status": "unconfigured",
            "message": "知识库地址或访问令牌尚未配置",
        }

    try:
        async with httpx.AsyncClient(
            timeout=15,
            follow_redirects=False,
        ) as client:
            response = await client.post(
                base.rstrip("/") + "/v1/search",
                json={"question": question},
                headers={"Authorization": "Bearer " + token},
            )
            if not response.is_success:
                if response.status_code in (401, 403):
                    return {
                        "status": "authorization_error",
                        "message": "知识库鉴权失败，请检查访问授权",
                    }
                return {
                    "status": "http_error",
                    "code": response.status_code,
                    "message": "知识库服务请求失败",
                }
            data = response.json()
            passages = _parse_passages(data)
    except httpx.TimeoutException:
        return {"status": "timeout", "message": "知识库检索超时"}
    except (httpx.HTTPError, httpx.InvalidURL, ValueError):
        return {
            "status": "connection_or_format_error",
            "message": "知识库连接失败或响应格式异常",
        }

    if not passages:
        return {"status": "no_results", "passages": []}
    return {"status": "ok", "passages": passages}
