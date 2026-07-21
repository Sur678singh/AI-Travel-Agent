from langchain_groq import ChatGroq
from dotenv import load_dotenv
from langgraph.graph import StateGraph,START,END
from typing import TypedDict,List,Any,Annotated
from pydantic import BaseModel
from operator import add
import json,os,re
from serpapi.google_search import GoogleSearch
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# ********************************************** Env File And LLM ********************************************
load_dotenv()
# llm
llm=ChatGroq(model='openai/gpt-oss-120b')

# ********************************************* FastAPI Server ***********************************************
app=FastAPI()
# cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"]
)

# *********************************Serve Frontend UI****************************
app.mount("/public",StaticFiles(directory='public'),name='public')
# get request from server
@app.get("/")
def serve_frontend():
    return FileResponse("public/index.html")


# ********************************************* STATE *********************************************************
class TravelState(TypedDict):
    query:str
    category:str
    destination:str
    origin: str
    departure_date: str
    return_date: str
    budget: int
    flight_results:Annotated[List[Any],add]
    hotel_results:Annotated[List[Any],add]
    all_prices:List[Any]
    ranking:List[Any]
    recommendations:str

# ******************************************* Function for Graph ***********************************************
# 🛠️ HELPER FUNCTIONS
def extract_json(text):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except:
            return {}
    return {}


# query node
def query_analyzer(state:TravelState):
    query=state['query']
    # prompt
    prompt=f""" Analyze this travel query.

    Query:{query}

Extract:
1. origin city
2. destination city
3. departure date
4. return date
5. budget

Extract dates in YYYY-MM-DD format.
Return  Valid JSON ONLY:

{{
"category":"",
"origin":"",
"destination":"",
"departure_date":"",
"return_date":"",
"budget":0
}}
"""
    response=llm.invoke(prompt).content

    raw=extract_json(response)
    raw:dict=raw

    if not raw:
        return {

            "category":"flight",

            "origin":"Mumbai",

            "destination":"Tokyo",

            "departure_date":"2026-10-01",

            "return_date":"2026-10-10",

            "budget":1500

        }

    return {
        "category": raw.get("category",""),
        "origin": raw.get("origin",""),
        "destination": raw.get("destination",""),
        "departure_date": raw.get("departure_date",""),
        "return_date": raw.get("return_date",""),
        "budget": raw.get("budget",0),
        }

# airport name node
def airport_resolver(state:TravelState):
    # prompt for extract airport symbol.
    prompt = f"""
Convert these cities to airport IATA codes.

Origin:
{state['origin']}

Destination:
{state['destination']}

Return JSON only:

{{
    "origin":"",
    "destination":""
}}
"""

    response = llm.invoke(prompt).content

    data = extract_json(response)

    return {
        "origin": data.get("origin"),
        "destination": data.get("destination")
    }

# flight node
def flight_agent(state:TravelState):
    destination=state['destination']
    origin=state['origin']
    params = {
        "engine": "google_flights",
        "departure_id": origin,
        "arrival_id": destination,
        "outbound_date": state['departure_date'],
        "return_date": state["return_date"],
        "currency": "USD",
        "hl": "en",
        "api_key": os.getenv("SERPAPI_API_KEY")
    }

    search = GoogleSearch(params)
    results = search.get_dict()

    flights = []

    if "best_flights" in results:
        for flight in results.get("best_flights",[])[:5]:
            flight:dict=flight

            airline = "Unknown"

            if flight.get("flights"):
                airline = (flight["flights"][0].get("airline", "Unknown"))

            flights.append({
                "provider": airline,
                "price": flight.get("price", 0)
            })

    return {'flight_results':flights}

# hotal node
def hotel_agent(state:TravelState):
    params = {
        "engine": "google_hotels",
        "q": state["destination"],
        "check_in_date": state['departure_date'],
        "check_out_date": state['return_date'],
        "currency": "USD",
        "api_key": os.getenv("SERPAPI_API_KEY")
    }

    search = GoogleSearch(params)
    results = search.get_dict()

    hotels_list = []

    if "properties" in results:

        for hotel in results["properties"][:5]:
            hotel:dict=hotel
            # append list
            hotels_list.append({
                "name": hotel.get("name"),
                "price": hotel.get("rate_per_night", {}).get("lowest", 0),
                "rating": hotel.get("overall_rating", 0)
            })

    return {'hotel_results':hotels_list}

# price agent
def price_agent(state:TravelState):
    # collect prices for all things
    prices=[]
    # flight prices
    prices.extend(state.get('flight_results',[]))
    
    # hotal prices
    prices.extend(state.get('hotel_results',[]))
    
    # total prices
    state['all_prices']=prices

    return {'all_prices': prices}

# Ranking agent
def ranking_agent(state:TravelState):
    data=state['all_prices']

    prompt=f"""Rank these travel options.

    Consider:

    - Price
    - Rating
    - Value

    Data:{data}

Return Best option.
"""
    res=llm.invoke(prompt).content

    return {'ranking':res}

# recommendations agent
def recommendation_agent(state:TravelState):

    if state["category"]=="flight" and not state["flight_results"]:

        return {
            "recommendations":
            "Sorry, no flight data was found for this route and date."
        }

    if state["category"]=="hotel" and not state["hotel_results"]:

        return {
            "recommendations":
            "Sorry, no hotel data was found."
        }
      
    # prompt
    prompt=f"""
You are a travel advisor.

User Query:{state['query']}

Ranking:{state['ranking']}

Flight Result:{state['flight_results']}

Hotel Result:{state['hotel_results']}

Rules:
- Maximum 5 lines.
- Do not generate itinerary.
- Do not explain in paragraphs.
- Use bullet points.
- Mention only best flight.
- Mention only best hotel.
- Mention total estimated cost.
- Mention why it is recommended.

Return:

🏆 Best Match

✈ Flight: <name>

💰 Flight Price: <price>

🏨 Hotel: <name>

⭐ Rating: <rating>

💵 Total Cost: <cost>

📌 Reason: <one sentence>
Do not create or assume new flights.
Give recommendation ONLY from the provided data.

"""
    res=llm.invoke(prompt).content

    return {'recommendations':res}

# ******************************************** Graph *************************************************************
graph=StateGraph(TravelState)
# add node
graph.add_node('analyzer',query_analyzer)
graph.add_node('airport',airport_resolver)
graph.add_node('flight',flight_agent)
graph.add_node('hotel',hotel_agent)
graph.add_node('price',price_agent)
graph.add_node('ranking',ranking_agent)
graph.add_node('recommendation',recommendation_agent)
# add node
graph.add_edge(START,'analyzer')
graph.add_edge('analyzer','airport')
graph.add_edge('airport','flight')
graph.add_edge('airport','hotel')
graph.add_edge('flight','price')
graph.add_edge('hotel','price')
graph.add_edge('price','ranking')
graph.add_edge('ranking','recommendation')
graph.add_edge('recommendation',END)

agent=graph.compile()

# ********************************************* Connect FastAPI *****************************************************
class Query(BaseModel):
    query:str

# post request
@app.post("/TravelRes")
def travelResponse(q:Query):
    # invoke agent
    results=agent.invoke({'query':q.query})

    return {
        'category':results.get('category',''),
        'destination':results.get('destination',''),
        'origin':results.get('origin',''),
        'departure_date':results.get('departure_date',''),
        'return_date':results.get('return_date',''),
        'flight_results':results.get('flight_results',[]),
        'hotel_results':results.get('hotel_results',[]),
        'ranking':results.get('ranking',[]),
        'recommendations':results.get('recommendations','')
    }
