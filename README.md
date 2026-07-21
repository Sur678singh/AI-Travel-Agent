# 🏥 ✈️ AI Travel Comparison Agent — Intelligent Travel Assistant using LangGraph

An AI-powered Travel Comparison System built using LangGraph, LangChain, Groq LLM, SerpAPI, and FastAPI. The application analyzes a user's travel query, searches for flights and hotels, ranks available options, and recommends the best travel plan based on price, ratings, and overall value.

---

# 🚀 Features

## ✅ Natural Language Travel Query Processing
## ✅ Multi-Agent Architecture using LangGraph
## ✅ Flight Search using Google Flights (SerpAPI)
## ✅ Hotel Search using Google Hotels (SerpAPI)
## ✅ Airport Code Resolution using AI
## ✅ Travel Option Ranking
## ✅ AI-Based Travel Recommendation
## ✅ FastAPI Backend
## ✅ Chrome Extension Ready API
## ✅ Structured Travel Planning Workflow

---

# 🧠 Tech Stack

## AI / LLM
- LangGraph
- LangChain
- Groq LLM (gpt-oss-120b)

## Backend
- FastAPI
- Python

## API
- Serp API

## Frontend
- HTML
- CSS
- JavaScript

---

# 📂 Project Structure

```bash
AI Travel Agent/
│
├── TravelAgent.py
├── .env
├── requirements.txt
│
├── public/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
└── README.md
```

---

# ⚙️ Installation

## 1️⃣ Clone Repository

```bash
git clone https://github.com/yourusername/travel-comparison-agent.git
cd travel-comparison-agent
```

---

## 2️⃣ Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / Mac

```bash
source venv/bin/activate
```

---

## 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

---

# ▶️ Run Backend

```bash
uvicorn app:app --reload
```

Backend runs on:

```bash
http://127.0.0.1:8000
```

---

# 🌐 Run Frontend

Simply open:

```bash
index.html
```

or use Live Server in VS Code.

---

# 📡 API Endpoint

## POST `/TravelRes`

### Request Query

``` query
{ "query": "Find flights from Mumbai to Tokyo from 1 October to 5 October under $1500" }
```
---

# Response

``` answer
{ "category": "flight_hotel", 
  "origin": "Mumbai", 
  "destination": "Tokyo", 
  "departure_date": "2026-10-01", 
  "return_date": "2026-10-05", 
  "budget": 1500,
   "flight_results": [ 
      { "provider": "Singapore Airlines", "price": 802 } ],
   "hotel_results": [ 
      { "name": "Secluded 5-BR Retreat", "price": "$428", "rating": 5.0 } ],
   "recommendations": 
   { "best_flight": "Singapore Airlines", "flight_price": 802, "best_hotel": "Secluded 5-BR Retreat", "hotel_price": 428, "total_cost": 1230, "reason": "Best value under budget" } 
}
```


---

# 🧠 LangGraph Workflow

```text
START
   ↓
Query Analyzer Agent
   ↓
Airport Resolver Agent
               ↓
 ┌──────────────────────────────┐
 ↓                              ↓
Flight                        Hotel
                ↓
      Price Collector
                 ↓
       Ranking Agent
                 ↓
      Recommendation Agent
                 ↓ 
                END
```

---

# 💡 Example Queries

## Query Analyzer Agent

```text
Extracts:

Travel Category
Origin City
Destination City
Departure Date
Return Date
Budget

Example:

{
  "category": "flight_hotel",
  "origin": "Mumbai",
  "destination": "Tokyo",
  "departure_date": "2026-10-01",
  "return_date": "2026-10-05",
  "budget": 1500
}
```

## Recommendation Agent
```text
Generates the final recommendation.

Example:

{
  "best_flight": "Singapore Airlines",
  "flight_price": 802,
  "best_hotel": "Secluded 5-BR Retreat",
  "hotel_price": 428,
  "total_cost": 1230,
  "reason": "Best value under budget"
}
```


# 🔮 Future Improvements

- Rental Car Agent
- Expedia Integration
- Booking.com Integration
- Amadeus Flight API
- Real-Time Price Alerts
- User Authentication
- Travel History Tracking
- Chrome Extension UI
- Budget Optimization Agent
- Multi-City Trip Planning

---

# ⚠️ Disclaimer

This project is for **educational and research purposes only**.  
---

# 👨‍💻 Author

**Suryansh Singh**

AI & Data Science Enthusiast  
Passionate about building intelligent AI systems using LLMs, LangGraph, and Deep Learning.

---

# ⭐ If you like this project

Give this repository a ⭐ on GitHub!