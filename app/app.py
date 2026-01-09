from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.etherscanapi import etherscan_raw_data
from app.zapper import zapper
from app.analysis import analyze_top_counterparties, calculate_flow_metrics, extract_portfolio_data, first_transaction, last_transaction
import traceback

app = FastAPI()

# CORS middleware - allows frontend to communicate with this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://ox-analyze.lovable.app",  # Production frontend
        "http://localhost:5173",            # Local development
        "http://localhost:3000",            # Local development alt
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/analyze/{address}")
async def analyze_wallet(address: str):
    eth = etherscan_raw_data()
    zap = zapper()
    
    try:
        # Fetch data from etherscan
        tx_data = await eth.get_tx_lists_single_address(address)
        
        # Fetch data from zapper
        zapper_data = await zap.get_balances(address)
        
        # Run analysis functions
        top_counterparties = analyze_top_counterparties(tx_data, address)
        flow_metrics = calculate_flow_metrics(tx_data, address)
        first_tx = first_transaction(tx_data, address)
        last_tx = last_transaction(tx_data, address)
        portfolio = extract_portfolio_data(zapper_data)
        
        return {
            "address": address,
            "portfolio": portfolio,
            "flow_metrics": flow_metrics,
            "first_transaction": first_tx,
            "last_transaction": last_tx,
            "top_counterparties": top_counterparties[:10]  # Top 10
        }
    
    except Exception as e:
        print(f"ERROR: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        await eth.close()
        await zap.close()