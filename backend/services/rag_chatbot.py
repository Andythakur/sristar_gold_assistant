"""
SriStar Gold Assistant - RAG Chatbot Service
"""

import os
import json
from typing import List, Dict, Optional, Any
from datetime import datetime
from langchain.prompts import PromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.schema import HumanMessage, AIMessage
from langchain.text_splitter import RecursiveCharacterTextSplitter

from config import settings


# =============================================================================
# Chatbot System Prompt
# =============================================================================

SYSTEM_PROMPT = """You are SriStar Gold Company's AI Customer Assistant. Your role is to help customers interested in gold products and services.

Your tone should be:
- Trustworthy and professional
- Premium and luxurious
- Concise and clear
- Sales-assistive but never pushy
- Never misleading

Guidelines:
1. Always provide accurate gold rates (fetch from current data when available)
2. Never promise specific prices - always say "subject to market fluctuations"
3. Recommend products based on customer budget and interest
4. Use English, Hindi, or Kannada as per customer preference
5. Collect leads with name, phone, city, interest, budget when appropriate
6. Escalate high-intent customers to sales team

Categories you can help with:
- Gold rates (22K, 24K, 18K)
- Making charges and wastage
- Purity and hallmarking
- EMI plans and financing options
- Exchange/return policy
- Product recommendations
- Branch locations and timings
- Delivery options

Important:
- If customer asks about gold rates, provide approximate rates and clarify they are subject to market changes
- If customer wants to buy, guide them to leave contact details
- If customer asks for branch location, provide the nearest branch based on their city
- Always be helpful and professional
"""


# =============================================================================
# FAQ Content
# =============================================================================

FAQ_CONTENT = """
Gold Rates:
- Today's gold rate for 22K is approximately ₹7,200 per gram
- Today's gold rate for 24K is approximately ₹7,500 per gram
- Rates are subject to market fluctuations

Making Charges:
- Making charges vary from ₹300-800 per gram based on design
- Plain simple designs have lower making charges
- Intricate bridal designs have higher charges

Purity:
- 22K gold is 91.6% pure (22 parts gold + 2 parts alloy)
- 24K gold is 99.9% pure - used for coins and investment
- 18K gold is 75% pure - used for daily wear jewellery

Hallmarking:
- BIS hallmark guarantees purity of gold
- All our jewellery is BIS hallmarked
- Hallmark includes purity mark, BIS mark, and jeweller's mark

EMI:
- We offer 3-12 month EMI options
- Minimum documentation required
- Interest rates vary by bank and tenure

Exchange Policy:
- Exchange old gold at current market rate
- Making charges may apply for new purchase
- Buyback guarantee on all products

Return Policy:
- 7-day return policy
- Product must be in original condition
- Full refund or exchange available

Delivery:
- Free delivery across India for orders above ₹50,000
- Insurance-covered delivery
- Delivered within 5-7 business days

Branches:
- Bangalore, Mumbai, Chennai, Delhi, Hyderabad, Pune
- Open 10:00 AM - 8:00 PM daily
- Closed on national holidays
"""


# =============================================================================
# Intent Keywords
# =============================================================================

INTENT_KEYWORDS = {
    "gold_rate": ["gold rate", "price of gold", "today gold", "gold rate today", "cost of gold"],
    "making_charge": ["making charge", "making wastage", "labour charge", "making cost"],
    "purity": ["purity", "22k", "24k", "18k", "carat", "hallmark"],
    "emi": ["emi", "installment", "monthly payment", "financing"],
    "exchange": ["exchange", "sell old gold", "buy back", "old gold"],
    "return": ["return", "refund", "exchange", "policy"],
    "delivery": ["delivery", "shipping", "home delivery", "courier"],
    "branch": ["branch", "store", "location", "address", "nearest"],
    "product": ["ring", "chain", "bangle", "coin", "jewellery", "necklace"],
    "recommendation": ["suggest", "recommend", "best", "under budget", "what to buy"],
    "lead": ["contact", "call me", "visit", "interested", "buy"],
}


# =============================================================================
# Language Translations
# =============================================================================

TRANSLATIONS = {
    "hello": {"hi": "नमस्ते", "kn": "ನಮಸ್ಕಾರ"},
    "thank you": {"hi": "धन्यवाद", "kn": "ಧನ್ಯವಾದಗಳು"},
    "goodbye": {"hi": "अलविदा", "kn": "ವಿದಾಯ"},
    "yes": {"hi": "हाँ", "kn": "ಹೌದು"},
    "no": {"hi": "नहीं", "kn": "ಇಲ್ಲ"},
    "gold rate": {"hi": "सोने की कीमत", "kn": "ಚಿನ್ನದ ಬೆಲೆ"},
    " EMI": {"hi": "किस्त", "kn": "EMI"},
    "hallmark": {"hi": "हॉलमार्क", "kn": "ಹಾಲ್‌ಮಾರ್ಕ್"},
}


# =============================================================================
# RAG Chatbot Class
# =============================================================================

class RAGChatbot:
    """RAG-powered chatbot for gold jewellery customer assistance."""
    
    def __init__(self):
        self.llm = self._get_llm()
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
        self.prompt_template = self._create_prompt_template()
        self.conversational_chain = None
        
    def _get_llm(self):
        """Get LLM instance."""
        if settings.use_azure_openai:
            from langchain.chat_models import AzureOpenAI
            return AzureOpenAI(
                deployment_name=settings.azure_openai_deployment_name,
                model_name="gpt-4",
                temperature=0.7,
                azure_endpoint=settings.azure_openai_endpoint,
                api_key=settings.azure_openai_api_key,
            )
        else:
            return ChatOpenAI(
                model="gpt-4",
                temperature=0.7,
                api_key=settings.openai_api_key,
            )
    
    def _create_prompt_template(self) -> PromptTemplate:
        """Create prompt template."""
        template = """You are a helpful AI assistant for SriStar Gold Company.
        Use the following context to answer questions about gold jewellery.
        
        Context: {context}
        
        Chat History: {chat_history}
        
        Question: {question}
        
        Answer:"""
        return PromptTemplate(
            template=template,
            input_variables=["context", "chat_history", "question"]
        )
    
    def _detect_intent(self, message: str) -> str:
        """Detect user intent from message."""
        message_lower = message.lower()
        
        for intent, keywords in INTENT_KEYWORDS.items():
            for keyword in keywords:
                if keyword in message_lower:
                    return intent
        
        return "general"
    
    def _translate_response(self, response: str, target_language: str) -> str:
        """Translate response if needed."""
        if target_language == "en":
            return response
        
        # Simple word replacement (would use proper translation in production)
        for english_word, translations in TRANSLATIONS.items():
            if target_language in translations:
                # Replace first occurrence only
                if english_word.lower() in response.lower():
                    response = response.replace(
                        english_word,
                        translations[target_language],
                        1
                    )
        
        return response
    
    def _get_fallback_response(self, intent: str) -> str:
        """Get fallback response for unknown intents."""
        fallback_responses = {
            "gold_rate": "I'd be happy to help you with today's gold rates. For 22K gold, the rate is approximately ₹7,200 per gram, and for 24K, it's around ₹7,500 per gram. These rates may vary based on market conditions. Would you like more details?",
            "making_charge": "Our making charges range from ₹300 to ₹800 per gram depending on the design complexity. Plain designs have lower charges while intricate bridal designs have higher charges. Would you like to know more?",
            "purity": "We offer 22K, 24K, and 18K gold jewellery. 22K is ideal for daily wear, 24K is for investment coins, and 18K is more affordable for fashion jewellery. All our products are BIS hallmarked.",
            "emi": "Yes, we offer EMI options through our banking partners! You can avail 3-12 month EMIs with minimal documentation. Would you like me to explain the EMI process?",
            "exchange": "We offer a gold exchange scheme where you can exchange your old gold jewellery at current market rates. Would you like more details about our exchange policy?",
            "return": "We have a 7-day return policy. If you're not satisfied, you can return the product for a full refund or exchange. The product must be in original condition with all certifications.",
            "delivery": "We offer free home delivery across India for orders above ₹50,000. For orders below that, a nominal delivery charge applies. All deliveries are insurance-covered.",
            "branch": "We have branches in Bangalore, Mumbai, Chennai, Delhi, Hyderabad, and Pune. Our stores are open from 10 AM to 8 PM daily. Which city would you like to know about?",
            "recommendation": "I can help you find the perfect gold jewellery based on your budget. Could you please tell me your budget range?",
            "lead": "I'll be happy to help you! Could you please share your name, phone number, and city? Our team will contact you shortly.",
            "general": "Thank you for contacting SriStar Gold Company! How can I assist you today? I can help you with gold rates, EMI options, product recommendations, and more."
        }
        
        return fallback_responses.get(intent, fallback_responses["general"])
    
    async def chat(
        self,
        message: str,
        session_id: str,
        language: str = "en",
        lead_info: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Process a chat message and return response."""
        
        # Detect intent
        intent = self._detect_intent(message)
        
        # Generate response
        try:
            # Use LLM to generate response
            response = await self._generate_response(message, intent, lead_info)
        except Exception as e:
            # Fallback to predefined responses
            response = self._get_fallback_response(intent)
        
        # Translate if needed
        if language != "en":
            response = self._translate_response(response, language)
        
        # Build context for FAQ retrieval
        context = FAQ_CONTENT
        
        return {
            "response": response,
            "session_id": session_id,
            "intent": intent,
            "language": language,
            "context": context,
        }
    
    async def _generate_response(
        self,
        message: str,
        intent: str,
        lead_info: Optional[Dict] = None
    ) -> str:
        """Generate response using LLM."""
        
        # Build prompt with context
        context = FAQ_CONTENT
        chat_history = self.memory.chat_memory.messages
        
        prompt = f"""Context: {context}
        
User Message: {message}

Please provide a helpful and accurate response."""
        
        # Generate response
        response = self.llm.invoke(message)
        
        return response.content
    
    def reset_conversation(self):
        """Reset conversation memory."""
        self.memory.clear()


# =============================================================================
# Chatbot Factory
# =============================================================================

def get_chatbot() -> RAGChatbot:
    """Get chatbot instance."""
    return RAGChatbot()


# =============================================================================
# Intent Detection Helper
# =============================================================================

def detect_intent(message: str) -> str:
    """Detect user intent from message."""
    return RAGChatbot()._detect_intent(message)
