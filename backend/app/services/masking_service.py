"""脱敏引擎 - 差异化脱敏策略"""
import re
from typing import List, Dict
from loguru import logger

class MaskingService:
    """差异化脱敏引擎，依据安全等级执行不同脱敏策略"""

    def apply_masking(self, sensitive_items: List[Dict]) -> List[Dict]:
        """对识别出的敏感项应用脱敏策略"""
        results = []
        for item in sensitive_items:
            if not item.get('is_sensitive'):
                item['masked_text'] = item['text']
                item['mask_method'] = 'none'
                results.append(item)
                continue

            level = item.get('sensitive_level', 'L2')
            stype = item.get('sensitive_type', '')
            text = item.get('text', '')

            if level == 'L4':
                masked = self._full_mask(text, stype)
                method = 'full_mask'
            elif level == 'L3':
                masked = self._replace_mask(text, stype)
                method = 'replace'
            elif level == 'L2':
                masked = self._partial_mask(text, stype)
                method = 'partial'
            else:
                masked = text
                method = 'none'

            item['masked_text'] = masked
            item['mask_method'] = method
            results.append(item)
        return results

    def _full_mask(self, text: str, stype: str) -> str:
        """完全遮盖 - L4机密"""
        # ID card number: show first 4 and last 4
        id_match = re.search(r'\b\d{17}[\dXx]\b', text)
        if id_match:
            num = id_match.group()
            return text.replace(num, num[:4] + '*' * 10 + num[-4:])

        # Bank card: show first 4 and last 4
        bank_match = re.search(r'\b\d{16,19}\b', text)
        if bank_match:
            num = bank_match.group()
            return text.replace(num, num[:4] + '*' * (len(num) - 8) + num[-4:])

        # Password
        if 'password' in text.lower() or '密码' in text:
            return re.sub(r'(Password|password|密码)[:=\s]*\S+', r'\1: ********', text, flags=re.IGNORECASE)

        # Key/Token
        if 'key' in text.lower() or 'token' in text.lower():
            return re.sub(r'(\S{6,})', '********', text)

        # Default: full cover
        return '[MASKED-L4]' + '*' * min(len(text), 10)

    def _replace_mask(self, text: str, stype: str) -> str:
        """替换关键信息 - L3敏感"""
        # Phone number: show first 3 and last 4
        phone_match = re.search(r'1[3-9]\d{9}', text)
        if phone_match:
            num = phone_match.group()
            return text.replace(num, num[:3] + '****' + num[-4:])

        # Email: hide username part
        email_match = re.search(r'[\w.-]+@[\w.-]+\.\w+', text)
        if email_match:
            parts = email_match.group().split('@')
            return text.replace(email_match.group(), parts[0][:2] + '***@' + parts[1])

        # Address: truncate after city
        addr_match = re.search(r'Address:\s*\S+', text, re.IGNORECASE)
        if addr_match:
            return re.sub(r'(Address:\s*\S+)', r'\1 [MASKED]', text, flags=re.IGNORECASE)

        # Name: mask surname
        name_match = re.search(r'Name:\s*\S+', text, re.IGNORECASE)
        if name_match:
            return re.sub(r'(Name:\s*)(\S+)', r'\1[MASKED]', text, flags=re.IGNORECASE)

        # Salary / money
        salary_match = re.search(r'\d{2,}[,\d]*\s*(CNY|yuan|元)', text, re.IGNORECASE)
        if salary_match:
            return text.replace(salary_match.group(), '**** ' + (salary_match.group(1) or ''))

        return text

    def _partial_mask(self, text: str, stype: str) -> str:
        """部分隐藏 - L2内部"""
        # Employee ID
        if re.search(r'(EMP|ID|工号)', text, re.IGNORECASE):
            return re.sub(r'(\w+\d+)', lambda m: m.group()[:3] + '****', text)
        # Department
        return text[:10] + '...' if len(text) > 12 else text

    def render_masked_document(self, original_pages: List[Dict], sensitive_items: List[Dict]) -> List[Dict]:
        """将脱敏结果渲染回文档"""
        mask_map = {}
        for item in sensitive_items:
            bi = item.get('block_index')
            mask_map[bi] = item.get('masked_text', item.get('text', ''))

        rendered_pages = []
        for page in original_pages:
            rendered_blocks = []
            for block in page.get('text_blocks', []):
                bi = block['block_index']
                masked = mask_map.get(bi, block['text'])
                rendered_blocks.append({
                    **block,
                    'masked_text': masked,
                    'is_masked': bi in mask_map
                })
            rendered_pages.append({**page, 'text_blocks': rendered_blocks})
        return rendered_pages


masking_service = MaskingService()
