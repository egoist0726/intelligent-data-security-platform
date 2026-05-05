"""LLM服务 - 敏感信息语义判断"""
import json
import re
from typing import List, Dict, Optional
from openai import OpenAI
from loguru import logger
from ..config import settings

SENSITIVE_RECOGNITION_PROMPT = """你是一个数据安全治理专家。请逐一分析以下文本块，判断是否包含敏感信息。

规则:
- 每个文本块都必须输出，按block_index顺序
- is_sensitive: true表示敏感, false表示不敏感
- sensitive_type必须从以下选取: 个人身份信息/联系方式/金融信息/账号凭证/商业秘密/内部业务/医疗健康
- sensitive_level: L1公开 L2内部 L3敏感 L4机密
- risk_score: 0-100的整数
- reasoning: 简短中文判断依据

## 待分析文本块（必须每个都输出）：
{text_blocks}

## 严格JSON输出（必须包含所有字段）：
{
    "findings": [
        {
            "block_index": 0,
            "text": "原文",
            "sensitive_type": "个人身份信息 或 null",
            "sensitive_level": "L3",
            "risk_score": 85,
            "is_sensitive": true,
            "reasoning": "包含身份证号"
        }
    ],
    "summary": {
        "total_blocks": 0,
        "sensitive_count": 0,
        "max_level": "L1"
    }
}
"""

class LLMService:
    """大语言模型服务"""

    def __init__(self):
        self.client = self._create_client()

    def _create_client(self) -> OpenAI:
        return OpenAI(
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY
        )

    def analyze_sensitive_info(self, text_blocks: List[Dict], knowledge_hints: Optional[str] = None) -> Dict:
        """分析文本块中的敏感信息"""
        blocks_desc = self._format_blocks(text_blocks)
        prompt = SENSITIVE_RECOGNITION_PROMPT.replace("{text_blocks}", blocks_desc)

        if knowledge_hints:
            prompt += "\n\n## 知识库参考信息（辅助判断）：\n" + knowledge_hints

        try:
            response = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "你是一个专业的数据安全治理专家，擅长识别文档中的敏感信息并依据国家标准进行分类分级。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS
            )
            content = response.choices[0].message.content
            return self._parse_response(content)
        except Exception as e:
            logger.error("LLM调用失败: {}".format(e))
            return self._fallback_result(text_blocks)

    def _format_blocks(self, blocks: List[Dict]) -> str:
        lines = []
        for b in blocks:
            lines.append("[Block {}] 文本: \"{}\" 位置: {}".format(
                b.get("block_index", 0), b.get("text", ""), b.get("position", {})
            ))
        return "\n".join(lines)

    def _parse_response(self, content: str) -> Dict:
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            match = re.search(r'\{[\s\S]*\}', content)
            if match:
                try:
                    return json.loads(match.group())
                except:
                    pass
        logger.warning("无法解析LLM回复: {}...".format(content[:200]))
        return {"findings": [], "summary": {"total_blocks": 0, "sensitive_count": 0}}

    def _fallback_result(self, blocks: List[Dict]) -> Dict:
        """LLM不可用时的降级方案：基于规则匹配"""
        patterns = {
            "个人身份信息": [
                (r'\b\d{17}[\dXx]\b', "L4", 90, "身份证号格式匹配"),
                (r'(姓名|名字)[：:]\s*[\u4e00-\u9fa5]{2,4}', "L3", 70, "姓名关键词匹配"),
            ],
            "联系方式": [
                (r'1[3-9]\d{9}', "L3", 85, "手机号格式匹配"),
                (r'[\w.-]+@[\w.-]+\.\w+', "L3", 75, "邮箱格式匹配"),
                (r'\d{3,4}-\d{7,8}', "L3", 70, "固话格式匹配"),
            ],
            "金融信息": [
                (r'\b\d{16,19}\b', "L4", 85, "银行卡号格式匹配"),
                (r'(金额|工资|薪酬|收入)[：:]\s*[\d,.]+', "L3", 80, "金融关键词匹配"),
            ],
            "账号凭证": [
                (r'(密码|password)[：:]\s*\S+', "L4", 95, "密码关键词匹配"),
            ],
        }
        findings = []
        for b in blocks:
            matched = False
            for stype, pats in patterns.items():
                for pat, level, score, reason in pats:
                    if re.search(pat, b['text'], re.IGNORECASE):
                        findings.append({
                            "block_index": b['block_index'],
                            "text": b['text'][:100],
                            "sensitive_type": stype,
                            "sensitive_level": level,
                            "risk_score": score,
                            "is_sensitive": True,
                            "reasoning": reason
                        })
                        matched = True
                        break
                if matched:
                    break
            if not matched:
                findings.append({
                    "block_index": b['block_index'],
                    "text": b['text'][:100],
                    "sensitive_type": None,
                    "sensitive_level": "L1",
                    "risk_score": 0,
                    "is_sensitive": False,
                    "reasoning": "未匹配到敏感信息特征"
                })

        levels = [f['sensitive_level'] for f in findings]
        max_level = "L1"
        for lv in ["L4", "L3", "L2", "L1"]:
            if lv in levels:
                max_level = lv
                break

        return {
            "findings": findings,
            "summary": {
                "total_blocks": len(blocks),
                "sensitive_count": sum(1 for f in findings if f['is_sensitive']),
                "max_level": max_level
            }
        }

llm_service = LLMService()
