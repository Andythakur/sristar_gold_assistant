# SriStar Gold Company AI Assistant

A production-ready AI Customer Assistant for gold/jewellery retail companies, similar to SriStar Gold Company.

---

## Overview

An intelligent customer-facing assistant that helps customers interested in gold products and services. The AI assistant handles customer inquiries 24/7, recommends products, captures leads, and escalates high-intent customers to the sales team.

### Key Features

- ✅ **FAQ Chatbot** - Answers gold buying FAQs accurately using RAG architecture
- ✅ **Product Recommendations** - Suggests products based on budget
- ✅ **Lead Capture** - Collects customer leads with OTP verification
- ✅ **Sales Alerts** - Notifies team for high-intent customers
- ✅ **Admin Dashboard** - Real-time analytics and lead management
- ✅ **Multilingual** - Supports English, Hindi, and Kannada
- ✅ **Multi-channel** - Deployable as Web Chat, WhatsApp, and Mobile Widget

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| **LLM** | OpenAI GPT-4 / Azure OpenAI |
| **Backend** | Python FastAPI |
| **Orchestration** | LangChain |
| **Vector DB** | Pinecone / Chroma |
| **Frontend** | Streamlit |
| **Database** | PostgreSQL |
| **Cloud** | Microsoft Azure |

---

## Project Structure

```
sristar_gold_assistant/
├── backend/                    # FastAPI backend
│   ├── main.py               # Main application
│   ├── config.py            # Configuration
│   ├── database.py         # Database models
│   ├── schemas/           # Pydantic schemas
│   ├── routers/           # API endpoints
│   ├── services/          # Business logic
│   │   ├── rag_chatbot.py
│   │   ├── product_recommender.py
│   │   ├── lead_scoring.py
│   │   └── sales_alert.py
│   └── utils/             # Utilities
├── frontend/                # Streamlit frontend
│   └── app.py            # Main application
├── data/                   # Sample data
│   ├── products.json
│   ├── branches.json
│   └── faqs.json
├── docs/                    # Documentation
├── .env.example
└── README.md
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL (local or cloud)
- OpenAI API Key

### Installation

```bash
# Clone the repository
git clone https://github.com/yourorg/sristar-gold-assistant.git
cd sristar_gold_assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
pip install -r requirements.txt
```

### Configuration

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your API keys
# Required:
# - OPENAI_API_KEY
# - DATABASE_URL
# - SECRET_KEY
```

### Run

```bash
# Backend (Terminal 1)
cd backend
uvicorn main:app --reload

# Frontend (Terminal 2)
cd frontend
streamlit run app.py
```

Visit http://localhost:8501 for the frontend.

---

## API Endpoints

### Chat API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/chat/message | Send message |
| GET | /api/chat/history/{session_id} | Get history |
| POST | /api/chat/reset | Reset conversation |

### Lead API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/leads/capture | Capture lead |
| POST | /api/leads/verify-otp | Verify OTP |
| GET | /api/leads | List leads |
| GET | /api/leads/{id} | Get lead |
| PUT | /api/leads/{id} | Update lead |

### Product API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/products | List products |
| GET | /api/products/recommend | Get recommendations |
| GET | /api/gold-rates/current | Current rates |

### Admin API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/admin/login | Admin login |
| GET | /api/admin/dashboard | Dashboard stats |
| GET | /api/admin/alerts | Sales alerts |

---

## Product Categories

| Category | Examples |
|----------|----------|
| **Coin** | 1g, 5g, 10g (24K) |
| **Chain** | 15g, 25g, 50g (22K) |
| **Ring** | 3g, 5g, 8g |
| **Bangle** | 20g, 40g |
| **Bridal** | Necklace sets |

---

## Security Features

- ✅ OTP verification for leads
- ✅ AES-256 phone encryption
- ✅ JWT admin authentication
- ✅ Rate limiting
- ✅ Spam prevention
- ✅ Audit logging

---

## Deployment

### Local Production

```bash
# Build Docker image
docker build -t sristar-gold-assistant .

# Run container
docker run -p 8000:8000 -env-file .env sristar-gold-assistant
```

### Azure Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed Azure deployment guide.

---

## Cost Estimate

### MVP (Monthly)

| Resource | Cost |
|----------|------|
| Azure App Service | ₹2,500 |
| Azure SQL | ₹1,500 |
| OpenAI API | ₹3,000 |
| **Total** | **₹7,000** |

### Enterprise (Monthly)

| Resource | Cost |
|----------|------|
| Azure App Service | ₹8,000 |
| Azure SQL | ₹5,000 |
| OpenAI API | ₹25,000 |
| Pinecone | ₹3,000 |
| Redis | ₹2,000 |
| **Total** | **₹43,000** |

---

## Future Upgrades

- [ ] Voice assistant (Speech-to-Text)
- [ ] WhatsApp Business integration
- [ ] AR try-on for jewellery
- [ ] CRM sync (Salesforce)
- [ ] Campaign automation
- [ ] Video call with sales staff

---

## License

MIT License - Feel free to use and modify for your business.

---

## Contact

- **Phone**: +91 80 1234 5678
- **Email**: info@sristargold.com
- **WhatsApp**: +91 98765 43210

---

*Built with ❤️ for the jewellery retail industry*
