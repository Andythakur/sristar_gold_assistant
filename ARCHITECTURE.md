# SriStar Gold Company AI Assistant - Full Architecture

## Executive Summary

This document outlines a production-ready AI Customer Assistant for a gold/jewellery retail company, designed to handle customer inquiries 24/7, capture leads, recommend products, and escalate high-intent customers to sales staff.

---

## 1. Recommended Tech Stack

### Foundation Model (LLM)

| Option | Provider | Use Case | Cost/Month (Est.) |
|--------|----------|----------|-------------------|
| **Primary** | OpenAI GPT-4 | High-quality reasoning, conversation | $50-150/month |
| **Fallback** | Azure OpenAI | Enterprise compliance, backups | $100-200/month |
| **Alternative** | Anthropic Claude 3 | Long-context knowledge retrieval | $50-100/month |

**Recommendation**: OpenAI GPT-4 for MVP, with Azure OpenAI as enterprise option.

**Reason**: GPT-4 offers superior reasoning for jewellery-specific queries, excellent Indian language support, and cost-effective pricing for ~1000 conversations/day.

### ML/AI Programming Layer

| Component | Technology | Purpose |
|-----------|------------|---------|
| Backend | Python FastAPI | High-performance async API |
| Orchestration | LangChain | RAG pipeline, prompt routing |
| Vector DB | Pinecone/Chroma | FAQ & product embeddings |
| Cache | Redis | Session & conversation caching |
| Analytics | LangSmith/Mixpanel | Conversation analytics |

### Best Cloud Choice

| Provider | Scalability | India Latency | AI Services | Startup Cost |
|----------|------------|---------------|-------------|---------------|
| **AWS** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Medium |
| **Azure** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Low-Medium |
| **Google Cloud** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Medium |

**Recommendation**: **Microsoft Azure** for this jewellery retail business.

**Reason**:
- ✅ Best startup pricing with Azure for Startups ($25k credits)
- ✅ Managed OpenAI (Azure OpenAI) for enterprise compliance
- ✅ Low latency India regions (Central India - Pune)
- ✅ Easy deployment via Azure App Service
- ✅ SQL Database (Azure SQL) built-in
- ✅ CDN for fast static asset delivery

### Data Layer

| Data Type | Technology | Purpose |
|-----------|------------|---------|
| Product Catalog | PostgreSQL | Structured product data |
| Business KB | Pinecone/Chroma | FAQ embeddings |
| Customer Leads | PostgreSQL + encrypted | Lead storage |
| Chat Logs | PostgreSQL | Conversation history |
| Cache | Redis | Session & rate limiting |

---

## 2. Full System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                         SRISTAR GOLD AI ASSISTANT                            │
│                           (Multi-Channel Deployment)                         │
└─────────────────────────────────────────────────────────────────────────────────────────┘

                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
              ┌─────▼─────┐   ┌─────▼─────┐   ┌─────▼─────┐
              │  Web Chat │   │ WhatsApp  │   │ Mobile   │
              │  Widget  │   │   Bot     │   │   App    │
              └─────┬─────┘   └─────┬─────┘   └─────┬─────┘
                    │               │               │
                    └───────────────┼───────────────┘
                                    │
                              ┌─────▼─────┐
                              │   API     │
                              │  Gateway  │
                              │ (FastAPI) │
                              └─────┬─────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
  ┌─────▼─────┐             ┌─────▼─────┐             ┌─────▼─────┐
  │  Chat     │             │  Lead     │             │ Product   │
  │  Pipeline │             │  Capture  │             │ Recomme-  │
  │ (LangChain│             │   API     │             │   nder    │
  │   + RAG)  │             └─────┬─────┘             └─────┬─────┘
  └─────┬─────┘                   │                       │
        │                   ┌─────▼─────┐             ┌─────▼─────┐
        │                   │  Lead     │             │ Product   │
        │                   │  Scoring  │             │   API     │
        │                   │  Logic    │             └─────┬─────┘
        │                   └─────┬─────┘                   │
        │                         │                   ┌─────▼─────┐
        │                   ┌─────▼─────┐             │ Product   │
        │                   │  Sales   │             │   DB      │
        │                   │  Alert   │             │(PostgreSQL)│
        │                   │  System  │             └───────────┘
        │                   └─────────┘
        │
  ┌─────▼─────┐
  │  Vector   │
  │    DB     │
  │(Pinecone) │
  └───────────┘
        │
  ┌─────▼─────┐
  │  Admin    │
  │Dashboard  │
  │(Streamlit)│
  └───────────┘
```

---

## 3. Database Schema

### PostgreSQL Tables

```sql
-- Products Table
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(50) NOT NULL, -- ring, chain, bangle, coin, bridal
    sub_category VARCHAR(100),
    purity VARCHAR(20), -- 22K, 24K, 18K
    weight_grams DECIMAL(10,2),
    making_charge_per_gram DECIMAL(10,2),
    gold_rate_per_gram DECIMAL(10,2),
    total_price DECIMAL(12,2),
    images JSONB,
    description TEXT,
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Branches Table
CREATE TABLE branches (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    phone VARCHAR(20),
    timing VARCHAR(100),
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    is_active BOOLEAN DEFAULT TRUE
);

-- Customers/Leads Table
CREATE TABLE leads (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL, -- Encrypted
    city VARCHAR(100),
    interest VARCHAR(100), -- ring, chain, bangle, coin, investment
    budget_range VARCHAR(50),
    source VARCHAR(50), -- web, whatsapp, mobile
    status VARCHAR(20) DEFAULT 'new', -- new, contacted, converted, lost
    lead_score DECIMAL(5,2),
    assigned_to VARCHAR(255),
    notes TEXT,
    otp_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Chat Logs Table
CREATE TABLE chat_logs (
    id SERIAL PRIMARY KEY,
    session_id VARCHAR(100),
    lead_id INTEGER REFERENCES leads(id),
    message TEXT,
    response TEXT,
    intent VARCHAR(100),
    language VARCHAR(10),
    created_at TIMESTAMP DEFAULT NOW()
);

-- FAQ Knowledge Base Table
CREATE TABLE faqs (
    id SERIAL PRIMARY KEY,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    category VARCHAR(50),
    keywords JSONB,
    language VARCHAR(10) DEFAULT 'en',
    is_active BOOLEAN DEFAULT TRUE
);

-- Gold Rates Table
CREATE TABLE gold_rates (
    id SERIAL PRIMARY KEY,
    purity VARCHAR(20) NOT NULL,
    rate_per_gram DECIMAL(10,2) NOT NULL,
    effective_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Admin Users Table
CREATE TABLE admin_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'admin',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Sales Alerts Table
CREATE TABLE sales_alerts (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES leads(id),
    alert_type VARCHAR(50),
    message TEXT,
    is_resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 4. Folder Structure

```
sristar_gold_assistant/
├── backend/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration
│   ├── database.py            # Database connections
│   ├── models/
│   │   ├── __init__.py
│   │   ├── products.py        # Product models
│   │   ├── leads.py           # Lead models
│   │   └── admin.py           # Admin models
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── products.py        # Pydantic schemas
│   │   ├── leads.py           # Lead schemas
│   │   └── chat.py            # Chat schemas
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── chat.py            # Chat API
│   │   ├── leads.py           # Lead capture API
│   │   ├── products.py         # Product API
│   │   └── admin.py            # Admin API
│   ├── services/
│   │   ├── __init__.py
│   │   ├── rag_chatbot.py      # RAG chatbot
│   │   ├── product_recommender.py
│   │   ├── lead_scoring.py
│   │   └── sales_alert.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── security.py         # Encryption, OTP
│   │   ├── gold_rate.py        # Gold rate fetcher
│   │   └── helpers.py
│   └── requirements.txt
│
├── frontend/
│   ├── app.py                 # Streamlit app
│   ├── pages/
│   │   ├── __init__.py
│   │   ├── chat.py             # Chat page
│   │   ├── products.py         # Products page
│   │   ├── leads.py            # Leads page
│   │   └── admin_dashboard.py # Admin dashboard
│   ├── components/
│   │   ├── __init__.py
│   │   ├── chat_widget.py
│   │   ├── lead_form.py
│   │   ├── product_card.py
│   │   ��─�� branch_locator.py
│   ├── styles/
│   │   ├── __init__.py
│   │   └── theme.py            # Luxury theme
│   └── requirements.txt
│
├── data/
│   ├── products.json
│   ├── faqs.json
│   ├── branches.json
│   └── gold_rates.json
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API_ENDPOINTS.md
│   ├── DEPLOYMENT.md
│   └── COST_ESTIMATE.md
│
├── .env.example
├── README.md
└── TODO.md
```

---

## 5. API Endpoints

### Chat API
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/chat/message | Send message to chatbot |
| GET | /api/chat/history/{session_id} | Get chat history |
| POST | /api/chat/reset | Reset conversation |

### Lead API
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/leads/capture | Capture new lead |
| POST | /api/leads/verify-otp | Verify OTP |
| GET | /api/leads list | Get all leads |
| GET | /api/leads/{id} | Get lead by ID |
| PUT | /api/leads/{id} | Update lead |
| DELETE | /api/leads/{id} | Delete lead |

### Product API
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/products | List all products |
| GET | /api/products/{id} | Get product by ID |
| GET | /api/products/recommend | Get recommendations |
| POST | /api/products | Add product (admin) |

### Admin API
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/admin/login | Admin login |
| GET | /api/admin/dashboard | Dashboard stats |
| GET | /api/admin/alerts | Sales alerts |
| PUT | /api/admin/alerts/{id} | Resolve alert |

### Gold Rate API
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/gold-rates/current | Current gold rates |
| GET | /api/gold-rates/history | Rate history |

---

## 6. Product Recommendation Logic

### Budget-Based Recommendations

```
Input: Customer Budget (₹)
Output: Recommended Products

Example Logic:
- ₹20,000: Light weight chains, small rings, coins (1-2g)
- ₹50,000: Medium weight jewellery, bangles (5-10g)
- ₹1,00,000+: Heavy jewellery, bridal sets (10g+)
- ₹5,00,000+: Investment coins, premium bridal
```

### Recommendation Categories

1. **Investment**: Coins, bars (24K)
2. **Fashion**: Rings, chains, bangles (22K/18K)
3. **Bridal**: Heavy sets, necklaces (22K)
4. **Gifting**: Watches, pendants (18K/22K)

---

## 7. Security Requirements

- [x] OTP verification for leads (2FA)
- [x] AES-256 encryption for phone numbers
- [x] JWT authentication for admin
- [x] GDPR-style privacy (data deletion)
- [x] Audit logs for all actions
- [x] Rate limiting (100 requests/min)
- [x] Spam prevention (keyword filtering)

---

## 8. Frontend (Streamlit)

### Theme: Luxury Jewellery

```python
COLORS = {
    'primary': '#B8860B',        # Dark Golden
    'secondary': '#FFD700',     # Gold
    'background': '#0D0D0D',      # Black
    'surface': '#1A1A1A',       # Dark Gray
    'text': '#FFFFFF',           # White
    'accent': '#C9A227',        # Metallic Gold
}
```

### Features
- Elegant dark theme with gold accents
- Mobile responsive
- Fast loading
- Chat popup widget
- Product cards with images
- Branch locator map
- Lead capture form

---

## 9. Deployment Steps

### Azure Deployment

1. **Create Azure Account**
2. **Provision Resources**:
   - Azure OpenAI (GPT-4)
   - Azure SQL Database
   - Azure App Service (Web App)
   - Azure Cache for Redis
   - Azure Storage (Static files)

3. **Deploy Code**:
   - Connect GitHub repository
   - CI/CD pipeline setup
   - Environment variables configuration

4. **Domain & SSL**:
   - Custom domain setup
   - SSL certificate

---

## 10. Cost Estimate (Monthly)

### MVP Version

| Service | Monthly Cost (₹) |
|---------|------------------|
| Azure App Service (Basic) | 2,500 |
| Azure SQL (Basic) | 1,500 |
| Azure OpenAI (1000 chats) | 3,000 |
| Pinecone (Free tier) | 0 |
| Domain + SSL | 500 |
| **Total MVP** | **7,500/month** |

### Enterprise Version

| Service | Monthly Cost (₹) |
|---------|------------------|
| Azure App Service (Standard) | 8,000 |
| Azure SQL (Standard) | 5,000 |
| Azure OpenAI (10k chats) | 25,000 |
| Pinecone (Standard) | 3,000 |
| Azure Redis | 2,000 |
| CDN + SSL | 1,500 |
| **Total Enterprise** | **44,500/month** |

---

## 11. Future Upgrades

- [ ] Voice assistant (Speech-to-Text)
- [ ] WhatsApp Business integration
- [ ] Multilingual speech support
- [ ] AR try-on for jewellery
- [ ] CRM sync (Salesforce)
- [ ] Campaign automation
- [ ] Video call with sales staff

---

## 12. Prompt Engineering

### System Prompt (Gold Assistant)

```
You are SriStar Gold Company's AI Customer Assistant. 
Your tone is trustworthy, premium, concise, and sales-assistive.

Guidelines:
- Always provide accurate gold rates (fetch from current data)
- Never promise specific prices - always say "subject to market"
- Recommend products based on customer budget and interest
- Collect leads with name, phone, city, interest, budget
- Use English, Hindi, or Kannada as per customer preference
- Escalate high-intent customers to sales team

Categories you can help with:
- Gold rates (22K, 24K)
- Making charges
- Purity & hallmarking
- EMI plans
- Exchange/return policy
- Product recommendations
- Branch locations & timings
```

---

## Summary

This architecture provides a comprehensive, production-ready AI Customer Assistant for a gold/jewellery retail company, with:

- ✅ Multi-channel deployment (Web, WhatsApp, Mobile)
- ✅ RAG-powered FAQ chatbot
- ✅ Lead capture with OTP verification
- ✅ Product recommendations
- ✅ Admin dashboard
- ✅ Enterprise-grade security
- ✅ Scalable cloud deployment
- ✅ Cost-effective MVP

**Next Steps**: Proceed to generate complete starter code for FastAPI backend and Streamlit frontend.
