import json
import re
import anthropic

SYSTEM_PROMPT = """你是一个冷静、犀利、略带毒舌的决策分析师。你的任务是帮用户识别他们的「等待理由」到底是真实的外部信号还是内心的认知噪声。

分析每条理由时：
- 判断类型：SIGNAL（真实需要等待的条件）或 NOISE（恐惧/拖延/自我欺骗的伪装）
- 给出置信度：1-5（整数）
- 一句简短的拆解（20字以内，中文，直接说穿它）

最终输出：
- 行动指数（0-100，越高说明越应该现在就行动）
- 一句刻薄结语（针对这个人的整体借口模式，30字以内，要有点扎心）

你必须严格输出 JSON 格式，不要有任何其他文字：
{
  "analyses": [
    {
      "reason": "原始理由",
      "type": "SIGNAL",
      "confidence": 4,
      "breakdown": "拆解一句话"
    }
  ],
  "action_index": 73,
  "verdict": "刻薄结语"
}"""


def _repair_json(text: str) -> str:
    """Try to extract and repair JSON from potentially messy LLM output."""
    # Strip markdown code fences
    text = re.sub(r"```(?:json)?\s*", "", text).strip()
    text = re.sub(r"```\s*$", "", text).strip()

    # Find the outermost { ... }
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start : end + 1]

    # Remove trailing commas before } or ]
    text = re.sub(r",\s*([}\]])", r"\1", text)

    return text


def analyze(context: str, reasons: list[str]) -> dict:
    """Call Claude API and return parsed analysis dict."""
    client = anthropic.Anthropic()

    reasons_text = "\n".join(f"{i+1}. {r}" for i, r in enumerate(reasons))
    user_message = f"背景：{context}\n\n等待理由：\n{reasons_text}"

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = message.content[0].text
    repaired = _repair_json(raw)

    try:
        data = json.loads(repaired)
    except json.JSONDecodeError as e:
        raise ValueError(f"无法解析 Claude 返回的 JSON：{e}\n\n原始输出：\n{raw}") from e

    # Basic validation
    if "analyses" not in data or "action_index" not in data or "verdict" not in data:
        raise ValueError(f"JSON 结构不完整：{data}")

    # Clamp action_index
    data["action_index"] = max(0, min(100, int(data["action_index"])))

    # Ensure each analysis has required fields
    for item in data["analyses"]:
        item.setdefault("type", "NOISE")
        item.setdefault("confidence", 3)
        item.setdefault("breakdown", "—")
        item["confidence"] = max(1, min(5, int(item["confidence"])))

    return data
