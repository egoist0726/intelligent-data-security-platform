"""OCR文档解析服务 - 基于 EasyOCR"""
import fitz  # PyMuPDF
import numpy as np
from PIL import Image
from pathlib import Path
from typing import List, Dict, Any
from loguru import logger

class OCRService:
    """文档OCR解析，提取文本块及坐标"""

    def __init__(self):
        self.reader = None

    def _init_reader(self):
        if self.reader is None:
            try:
                import easyocr
                self.reader = easyocr.Reader(['ch_sim', 'en'], gpu=False, verbose=False)
                logger.info("EasyOCR初始化成功 (ch_sim + en)")
            except Exception as e:
                logger.warning(f"EasyOCR初始化失败: {e}")
                self.reader = False

    def process_document(self, file_path: str) -> Dict[str, Any]:
        """处理文档，返回结构化的文本块列表"""
        path = Path(file_path)
        suffix = path.suffix.lower()
        if suffix == '.pdf':
            return self._process_pdf(path)
        elif suffix in ('.png', '.jpg', '.jpeg', '.bmp', '.tiff'):
            return self._process_image(path)
        else:
            raise ValueError(f"不支持的文件格式: {suffix}")

    def _process_pdf(self, path: Path) -> Dict[str, Any]:
        """处理PDF：先用PyMuPDF提取，失败则渲染页面用OCR"""
        doc = fitz.open(str(path))
        pages = []
        for page_idx in range(len(doc)):
            page = doc[page_idx]
            blocks = page.get_text("blocks")
            text_blocks = []
            for i, block in enumerate(blocks):
                x0, y0, x1, y1, text, block_type, _ = block
                text = text.strip()
                if not text or len(text.strip()) < 3:
                    continue
                if len(text) < 2:  # skip single-char garbage
                    continue
                text_blocks.append({
                    "block_index": len(text_blocks),
                    "text": text,
                    "position": {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0},
                    "source": "pdf_native"
                })

            if not text_blocks:
                # 扫描型PDF，用OCR
                pix = page.get_pixmap(dpi=200)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text_blocks = self._ocr_image(img)

            pages.append({
                "page_num": page_idx + 1,
                "width": page.rect.width,
                "height": page.rect.height,
                "text_blocks": text_blocks
            })
        doc.close()
        return {"page_count": len(pages), "pages": pages}

    def _process_image(self, path: Path) -> Dict[str, Any]:
        """处理图片文件"""
        img = Image.open(str(path)).convert("RGB")
        blocks = self._ocr_image(img)
        return {
            "page_count": 1,
            "pages": [{
                "page_num": 1,
                "width": img.width,
                "height": img.height,
                "text_blocks": blocks
            }]
        }

    def _ocr_image(self, image: Image.Image) -> List[Dict]:
        """使用EasyOCR识别图片中的文本"""
        self._init_reader()
        blocks = []
        if self.reader is False:
            logger.warning("EasyOCR不可用，返回空结果")
            return blocks
        try:
            arr = np.array(image)
            results = self.reader.readtext(arr)
            for i, (bbox, text, conf) in enumerate(results):
                if not text or len(text.strip()) < 2:
                    continue
                x = int(bbox[0][0])
                y = int(bbox[0][1])
                w = int(bbox[2][0] - bbox[0][0])
                h = int(bbox[2][1] - bbox[0][1])
                blocks.append({
                    "block_index": i,
                    "text": text.strip(),
                    "position": {"x": x, "y": y, "w": w, "h": h},
                    "ocr_confidence": float(conf),
                    "source": "easyocr"
                })
        except Exception as e:
            logger.error(f"OCR识别出错: {e}")
        return blocks


ocr_service = OCRService()
