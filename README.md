<p align="center">
  <h1>Intelligent Data Security Governance Platform</h1>
  <strong>基于 OCR + LLM + RAG 的智能数据安全治理平台</strong>
</p>

---

## Overview

With the Data Security Law and PIPL, enterprises need automated data security governance. Traditional regex/keyword approaches cannot handle unstructured data (scanned documents, screenshots).

This platform uses **OCR + LLM + RAG** for document-sensitive information detection, classification, grading, and masking.

### Core Pipeline

```
Upload -> OCR -> Dual-Engine (LLM+Regex) -> Classification -> Masking -> Audit
```

> **Innovation**: Rule Engine + LLM Dual-Engine Fusion. Regex handles structured patterns (ID cards, phones, bank cards) with high precision. LLM provides semantic understanding for contextual content. Addresses limited domain-specific training data.

---

## Features

- Multi-format: PDF, PNG, JPG, BMP, TIFF
- OCR: EasyOCR (Chinese + English)
- Dual-Engine Detection: Regex + LLM semantic analysis
- Automated Classification: L1-L4 (GB/T 35273-2020)
- Differentiated Masking: Full mask / Replace / Partial
- Vector Knowledge Base: ChromaDB + BGE Embedding (RAG)
- Audit Trail: Complete operation logging
- Dashboard: ECharts visualization
- RESTful API

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| OCR | EasyOCR + PyMuPDF |
| LLM | Qwen2.5-7B (Ollama) |
| Vector DB | ChromaDB + bge-small-zh-v1.5 |
| Backend | FastAPI (Python 3.12) |
| Database | SQLite + SQLAlchemy 2.0 |
| Frontend | Vue 3 + Element Plus |
| Charts | ECharts 5 |
| Standards | GB/T 35273-2020 |

---

## Quick Start

### Prerequisites
Python 3.12, Node.js 18+, Ollama

### Setup

```bash
# Backend
cd backend
py -3.12 -m venv venv
venv\Scriptsctivate
pip install -r requirements.txt

# LLM (Ollama)
ollama pull modelscope.cn/Qwen/Qwen2.5-7B-Instruct-GGUF:latest

# Frontend
cd frontend && npm install
```

### Launch

```bash
# Terminal 1: Backend (port 8000)
cd backend && python run.py

# Terminal 2: Frontend (port 5173)
cd frontend && npm run dev
```

Open: http://localhost:5173

---

## Usage

1. **Upload** - Drag drop PDF/image
2. **Scan** - Click Start Scan for full pipeline
3. **View** - Click Details for sensitive items
4. **Mask** - Click Apply Masking
5. **Monitor** - Dashboard with real-time stats
6. **Audit** - All operations logged

---

## API Reference

Base: `http://localhost:8000/api`

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /documents/upload | Upload file |
| GET | /documents/list | List documents |
| GET | /documents/{id} | Get document |
| DELETE | /documents/{id} | Delete document |
| POST | /recognition/scan | Scan sensitive info |
| GET | /recognition/results/{id} | Get results |
| POST | /masking/apply | Apply masking |
| GET | /dashboard/stats | Dashboard stats |
| GET | /audit/logs | Audit logs |

### cURL Example

```bash
curl -X POST http://localhost:8000/api/documents/upload -F file=@contract.pdf
curl -X POST http://localhost:8000/api/recognition/scan -H Content-Type:application/json -d '{"document_id":"ID"}'
curl -X POST http://localhost:8000/api/masking/apply -H Content-Type:application/json -d '{"document_id":"ID"}'
```

---

## Classification Standards (GB/T 35273-2020)

| Level | Name | Risk | Strategy | Examples |
|:-----:|------|------|:--------:|----------|
| L1 | Public | None | None | Company name, job title |
| L2 | Internal | Low | Partial | Employee ID, department |
| L3 | Sensitive | Medium | Replace | Phone, email, address |
| L4 | Confidential | High | Full Mask | ID card, bank card, password |

| Category | Examples | Level |
|----------|----------|:-----:|
| Personal Identity | Name, ID, passport | L3-L4 |
| Contact Info | Phone, email, address | L3 |
| Financial | Bank card, salary | L3-L4 |
| Credentials | Password, API key | L4 |
| Trade Secrets | Contract, pricing | L4 |
| Internal | Employee ID, org | L2 |

---

## Project Structure

```
backend/
  app/
    main.py              FastAPI entry
    config.py            Settings
    api/                 REST endpoints
      documents.py       Upload & CRUD
      recognition.py     Scan pipeline (CORE)
      masking.py         Masking application
      audit.py           Audit queries
      dashboard.py       Statistics
    services/            Business logic
      ocr_service.py     EasyOCR + MuPDF
      llm_service.py     LLM + Regex fallback
      knowledge_service.py  ChromaDB RAG
      masking_service.py    Masking engine
  knowledge_base/        JSON rule files
  requirements.txt

frontend/
  src/views/
    Dashboard.vue         Charts & stats
    DocumentUpload.vue    Upload & scan
    RecognitionResult.vue Detail view
    AuditLog.vue          Audit trail
    Settings.vue          Config
```

---

## Test Results

```
PDF: 8 blocks, L4, 6 sensitive items (ID + Phone + Bank + Address + Password + EmpID)
IMG: 8 blocks, L4, 6 sensitive items (Name + ID + Phone + Bank + Emergency Contact)
Mask: 12 blocks masked across 2 documents
Pipeline: Upload -> OCR -> LLM+Regex -> Classify -> Mask -> Audit
Status: ALL TESTS PASSED
```

---

## License

MIT

*Zhejiang Sci-Tech University | Bachelor Thesis*
