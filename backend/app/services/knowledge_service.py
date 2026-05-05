"""知识库服务 - ChromaDB向量检索 + RAG"""
import json
import os
from typing import List, Dict, Optional
from pathlib import Path
from loguru import logger
from ..config import settings

# 知识库数据（嵌入式，不依赖外部文件）
KNOWLEDGE_ENTRIES = [
    # 个人身份信息
    {"type": "个人身份信息", "level": "L4", "keywords": "身份证号,18位,公民身份号码,身份证", "rule": "18位数字或17位数字+X，需校验地区码和生日", "example": "330102199001011234", "mask": "3301**********1234", "standard": "GB/T 35273-2020 个人敏感信息"},
    {"type": "个人身份信息", "level": "L3", "keywords": "护照号,passport,护照", "rule": "中国护照为E+8位数字或G+8位数字", "example": "E12345678", "mask": "E********", "standard": "GB/T 35273-2020 个人敏感信息"},
    {"type": "个人身份信息", "level": "L3", "keywords": "姓名,名字,客户", "rule": "中文2-4字或英文姓名，需结合上下文判断是否属于个人", "example": "张三", "mask": "张*", "standard": "个人信息保护法 第4条"},
    
    # 联系方式
    {"type": "联系方式", "level": "L3", "keywords": "手机号,电话,mobile,phone", "rule": "1[3-9]+9位数字，共11位", "example": "13812345678", "mask": "138****5678", "standard": "GB/T 35273-2020 个人敏感信息"},
    {"type": "联系方式", "level": "L3", "keywords": "邮箱,email,E-mail", "rule": "xxx@xxx.xxx格式", "example": "zhangsan@company.com", "mask": "z***@company.com", "standard": "GB/T 35273-2020 个人敏感信息"},
    {"type": "联系方式", "level": "L3", "keywords": "地址,住址,家庭地址,通讯地址", "rule": "省-市-区-街道格式的详细地址", "example": "浙江省杭州市西湖区XX路XX号", "mask": "浙江省杭州市****", "standard": "个人信息保护法 第28条"},
    
    # 金融信息
    {"type": "金融信息", "level": "L4", "keywords": "银行卡,卡号,bank card", "rule": "16-19位数字，需通过Luhn算法校验", "example": "6222021234567890123", "mask": "6222********0123", "standard": "金融数据安全分级指南"},
    {"type": "金融信息", "level": "L3", "keywords": "工资,薪酬,收入,薪资", "rule": "金额数字+货币单位，需结合上下文", "example": "月薪25000元", "mask": "月薪****元", "standard": "个人信息保护法 敏感个人信息"},
    {"type": "金融信息", "level": "L3", "keywords": "交易金额,合同金额,支付金额", "rule": "数字金额，通常出现在合同、发票中", "example": "合同总金额：500,000元", "mask": "合同总金额：****元", "standard": "商业秘密保护规定"},
    
    # 账号凭证
    {"type": "账号凭证", "level": "L4", "keywords": "密码,password,pwd,口令", "rule": "任何形式的密码字段", "example": "password: abc123", "mask": "password: ******", "standard": "网络安全法 第42条"},
    {"type": "账号凭证", "level": "L4", "keywords": "API密钥,Token,AccessKey,SecretKey", "rule": "包含key/secret/token关键词的凭证", "example": "AKID1234567890abcdef", "mask": "AKID************", "standard": "数据安全法 第27条"},
    
    # 商业秘密
    {"type": "商业秘密", "level": "L4", "keywords": "合同条款,保密协议,NDA", "rule": "合同正文中的具体义务条款", "example": "乙方不得向任何第三方披露...", "mask": "[合同核心条款已脱敏]", "standard": "反不正当竞争法 第9条"},
    {"type": "商业秘密", "level": "L4", "keywords": "客户名单,客户信息,供应商", "rule": "具体客户公司名称+联系人+价格等组合信息", "example": "XX公司 联系人张三 采购价100万", "mask": "[客户信息已脱敏]", "standard": "商业秘密保护规定"},
    
    # 内部业务
    {"type": "内部业务", "level": "L2", "keywords": "工号,员工编号,employee ID", "rule": "企业内部员工编号", "example": "EMP001234", "mask": "EMP****", "standard": "企业内部数据管理规范"},
    {"type": "内部业务", "level": "L2", "keywords": "部门,组织,org chart", "rule": "内部组织架构信息", "example": "研发部-后端组", "mask": "[内部组织]", "standard": "企业内部数据管理规范"},
]

class KnowledgeService:
    """向量知识库服务 - 基于ChromaDB"""
    
    def __init__(self):
        self.collection = None
        self._initialized = False
    
    def _ensure_init(self):
        if self._initialized:
            return
        try:
            import chromadb
            from chromadb.config import Settings as ChromaSettings
            chroma_path = settings.CHROMA_PERSIST_DIR
            os.makedirs(chroma_path, exist_ok=True)
            client = chromadb.PersistentClient(path=chroma_path)
            
            # 尝试获取已有collection
            try:
                self.collection = client.get_collection("sensitive_knowledge")
                logger.info("加载已存在的知识库collection")
            except:
                self.collection = client.create_collection(
                    name="sensitive_knowledge",
                    metadata={"description": "敏感信息知识库"}
                )
                self._seed_knowledge()
            self._initialized = True
        except Exception as e:
            logger.warning(f"ChromaDB初始化失败: {e}，使用内存搜索")
            self.collection = None
            self._initialized = True
    
    def _seed_knowledge(self):
        """初始化知识条目"""
        if self.collection is None:
            return
        for i, entry in enumerate(KNOWLEDGE_ENTRIES):
            text = f"{entry['type']}: {entry['keywords']} - {entry['rule']} - {entry['standard']}"
            try:
                from sentence_transformers import SentenceTransformer
                model = SentenceTransformer(settings.EMBEDDING_MODEL)
                embedding = model.encode(text).tolist()
            except:
                embedding = None
            
            self.collection.add(
                ids=[f"entry_{i}"],
                documents=[text],
                metadatas=[entry],
                embeddings=[embedding] if embedding else None
            )
        logger.info(f"知识库已初始化，共{len(KNOWLEDGE_ENTRIES)}条知识条目")
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """检索相关知识条目"""
        self._ensure_init()
        results = []
        if self.collection:
            try:
                from sentence_transformers import SentenceTransformer
                model = SentenceTransformer(settings.EMBEDDING_MODEL)
                query_embedding = model.encode(query).tolist()
                chroma_results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=top_k
                )
                if chroma_results and chroma_results['metadatas']:
                    for meta in chroma_results['metadatas'][0]:
                        results.append(meta)
            except Exception as e:
                logger.warning(f"向量检索失败: {e}")
        
        # 降级：关键词匹配
        if not results:
            results = self._keyword_search(query, top_k)
        return results
    
    def _keyword_search(self, query: str, top_k: int = 5) -> List[Dict]:
        """关键词匹配作为降级方案"""
        scored = []
        for entry in KNOWLEDGE_ENTRIES:
            score = 0
            keywords = entry['keywords'].split(',')
            for kw in keywords:
                if kw.strip().lower() in query.lower():
                    score += 1
            if score > 0:
                scored.append((score, entry))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [e for _, e in scored[:top_k]]
    
    def get_level_rule(self, sensitive_type: str) -> str:
        """获取某类型的定级规则"""
        for entry in KNOWLEDGE_ENTRIES:
            if entry['type'] == sensitive_type:
                return entry['level']
        return "L2"
    
    def get_mask_example(self, sensitive_type: str) -> Optional[str]:
        """获取某类型的脱敏示例"""
        for entry in KNOWLEDGE_ENTRIES:
            if entry['type'] == sensitive_type:
                return entry.get('mask', '')
        return None

knowledge_service = KnowledgeService()
