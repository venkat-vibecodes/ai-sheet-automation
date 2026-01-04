"""
AI Sheet Automation - Main FastAPI Application
A REST API for automating Google Sheets operations with AI assistance.
"""

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from sheets_client import SheetsClient, get_sheets_client
from ai_processor import AIProcessor, get_ai_processor

# Load environment variables from project root
project_root = Path(__file__).parent.parent
load_dotenv(project_root / ".env")


# ============================================================================
# Pydantic Models for API
# ============================================================================

class ReadDataRequest(BaseModel):
    """Request model for reading spreadsheet data."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")


class WriteDataRequest(BaseModel):
    """Request model for writing data to spreadsheet."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    data: list[list[Any]] = Field(..., description="Data to write (2D array)")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")
    start_cell: str = Field("A1", description="Starting cell (e.g., 'A1')")
    clear_first: bool = Field(False, description="Clear sheet before writing")


class AppendRowsRequest(BaseModel):
    """Request model for appending rows."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    rows: list[list[Any]] = Field(..., description="Rows to append")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")


class AnalyzeDataRequest(BaseModel):
    """Request model for AI analysis."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")
    prompt: str = Field(..., description="Analysis prompt")


class QuestionRequest(BaseModel):
    """Request model for asking questions about data."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")
    question: str = Field(..., description="Question to ask about the data")


class FormulaRequest(BaseModel):
    """Request model for generating formulas."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")
    description: str = Field(..., description="Description of what the formula should do")


class CategorizeRequest(BaseModel):
    """Request model for categorizing data."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")
    categories: list[str] = Field(..., description="List of categories")
    criteria: str = Field(..., description="Criteria for categorization")
    output_column: Optional[str] = Field(None, description="Column letter to write results (e.g., 'F')")


class CreateSpreadsheetRequest(BaseModel):
    """Request model for creating a new spreadsheet."""
    title: str = Field(..., description="Title of the new spreadsheet")


class ShareSpreadsheetRequest(BaseModel):
    """Request model for sharing a spreadsheet."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    email: str = Field(..., description="Email to share with")
    role: str = Field("reader", description="Permission role: reader, writer, or owner")


# ============================================================================
# FastAPI Application
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("🚀 AI Sheet Automation API starting up...")
    print(f"📊 Sheets client initialized")
    
    # Check if OpenAI key is available
    if os.getenv("OPENAI_API_KEY"):
        print("🤖 OpenAI API key found - AI features enabled")
    else:
        print("⚠️  OPENAI_API_KEY not set - AI features will fail")
    
    yield
    
    # Shutdown
    print("👋 AI Sheet Automation API shutting down...")


app = FastAPI(
    title="AI Sheet Automation API",
    description="Automate Google Sheets operations with AI-powered analysis and insights.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Health & Info Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "AI Sheet Automation API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "sheets_client": "ready",
        "ai_processor": "ready" if os.getenv("OPENAI_API_KEY") else "no_api_key"
    }


# ============================================================================
# Spreadsheet CRUD Endpoints
# ============================================================================

@app.post("/sheets/read")
async def read_spreadsheet(request: ReadDataRequest):
    """Read all data from a spreadsheet."""
    try:
        client = get_sheets_client()
        data = client.read_as_dicts(request.spreadsheet_id, request.sheet_name)
        return {
            "success": True,
            "row_count": len(data),
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sheets/read-raw")
async def read_spreadsheet_raw(request: ReadDataRequest):
    """Read raw data (as 2D array) from a spreadsheet."""
    try:
        client = get_sheets_client()
        data = client.read_all_data(request.spreadsheet_id, request.sheet_name)
        return {
            "success": True,
            "row_count": len(data),
            "col_count": len(data[0]) if data else 0,
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sheets/write")
async def write_to_spreadsheet(request: WriteDataRequest):
    """Write data to a spreadsheet."""
    try:
        client = get_sheets_client()
        client.write_data(
            request.spreadsheet_id,
            request.data,
            request.sheet_name,
            request.start_cell,
            request.clear_first
        )
        return {
            "success": True,
            "message": f"Wrote {len(request.data)} rows starting at {request.start_cell}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sheets/append")
async def append_to_spreadsheet(request: AppendRowsRequest):
    """Append rows to a spreadsheet."""
    try:
        client = get_sheets_client()
        client.append_rows(request.spreadsheet_id, request.rows, request.sheet_name)
        return {
            "success": True,
            "message": f"Appended {len(request.rows)} rows"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sheets/create")
async def create_spreadsheet(request: CreateSpreadsheetRequest):
    """Create a new spreadsheet."""
    try:
        client = get_sheets_client()
        spreadsheet = client.create_spreadsheet(request.title)
        return {
            "success": True,
            "spreadsheet_id": spreadsheet.id,
            "url": spreadsheet.url,
            "title": spreadsheet.title
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/sheets/share")
async def share_spreadsheet(request: ShareSpreadsheetRequest):
    """Share a spreadsheet with a user."""
    try:
        client = get_sheets_client()
        client.share_spreadsheet(
            request.spreadsheet_id,
            request.email,
            request.role
        )
        return {
            "success": True,
            "message": f"Shared spreadsheet with {request.email} as {request.role}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# AI-Powered Endpoints
# ============================================================================

@app.post("/ai/analyze")
async def analyze_data(request: AnalyzeDataRequest):
    """Analyze spreadsheet data with a custom prompt."""
    try:
        sheets_client = get_sheets_client()
        ai_processor = get_ai_processor()
        
        # Read data
        data = sheets_client.read_as_dicts(request.spreadsheet_id, request.sheet_name)
        
        if not data:
            raise HTTPException(status_code=400, detail="Spreadsheet is empty")
        
        # Analyze with AI
        analysis = ai_processor.analyze_data(data, request.prompt)
        
        return {
            "success": True,
            "row_count": len(data),
            "analysis": analysis
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ai/summary")
async def get_summary(request: ReadDataRequest):
    """Generate a summary of the spreadsheet data."""
    try:
        sheets_client = get_sheets_client()
        ai_processor = get_ai_processor()
        
        data = sheets_client.read_as_dicts(request.spreadsheet_id, request.sheet_name)
        
        if not data:
            raise HTTPException(status_code=400, detail="Spreadsheet is empty")
        
        summary = ai_processor.generate_summary(data)
        
        return {
            "success": True,
            "row_count": len(data),
            "summary": summary
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ai/insights")
async def get_insights(request: ReadDataRequest):
    """Extract actionable insights from the data."""
    try:
        sheets_client = get_sheets_client()
        ai_processor = get_ai_processor()
        
        data = sheets_client.read_as_dicts(request.spreadsheet_id, request.sheet_name)
        
        if not data:
            raise HTTPException(status_code=400, detail="Spreadsheet is empty")
        
        insights = ai_processor.extract_insights(data)
        
        return {
            "success": True,
            "row_count": len(data),
            "insights": insights
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ai/question")
async def ask_question(request: QuestionRequest):
    """Answer a question about the spreadsheet data."""
    try:
        sheets_client = get_sheets_client()
        ai_processor = get_ai_processor()
        
        data = sheets_client.read_as_dicts(request.spreadsheet_id, request.sheet_name)
        
        if not data:
            raise HTTPException(status_code=400, detail="Spreadsheet is empty")
        
        answer = ai_processor.answer_question(data, request.question)
        
        return {
            "success": True,
            "question": request.question,
            "answer": answer
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ai/formula")
async def generate_formula(request: FormulaRequest):
    """Generate a Google Sheets formula based on description."""
    try:
        sheets_client = get_sheets_client()
        ai_processor = get_ai_processor()
        
        data = sheets_client.read_as_dicts(request.spreadsheet_id, request.sheet_name)
        
        # Even with empty data, we can generate formulas based on structure
        formula = ai_processor.generate_formula(data, request.description)
        
        return {
            "success": True,
            "description": request.description,
            "formula": formula
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/ai/categorize")
async def categorize_data(request: CategorizeRequest):
    """Categorize spreadsheet rows using AI."""
    try:
        sheets_client = get_sheets_client()
        ai_processor = get_ai_processor()
        
        data = sheets_client.read_as_dicts(request.spreadsheet_id, request.sheet_name)
        
        if not data:
            raise HTTPException(status_code=400, detail="Spreadsheet is empty")
        
        # Categorize with AI
        categorized_data = ai_processor.categorize_rows(
            data, 
            request.categories,
            request.criteria
        )
        
        # Optionally write results back to the spreadsheet
        if request.output_column:
            categories = [row.get("ai_category", "") for row in categorized_data]
            # Create column data with header
            col_data = [["AI Category"]] + [[cat] for cat in categories]
            
            # Write to the spreadsheet
            sheets_client.write_data(
                request.spreadsheet_id,
                col_data,
                request.sheet_name,
                f"{request.output_column}1"
            )
        
        return {
            "success": True,
            "row_count": len(categorized_data),
            "categorized_data": categorized_data,
            "written_to_sheet": request.output_column is not None
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# Feedback Summarization Endpoint
# ============================================================================

class SummarizeFeedbackRequest(BaseModel):
    """Request model for summarizing feedback."""
    spreadsheet_id: str = Field(..., description="Google Spreadsheet ID")
    sheet_name: Optional[str] = Field(None, description="Worksheet name (optional)")
    text_column: str = Field("A", description="Column containing raw text (e.g., 'A')")
    summary_column: str = Field("B", description="Column to write summaries (e.g., 'B')")
    start_row: int = Field(2, description="First data row (skip header, usually 2)")


@app.post("/ai/summarize-feedback")
async def summarize_feedback(request: SummarizeFeedbackRequest):
    """
    Read feedback from a column and generate AI summaries for each row.
    Writes the summaries back to the specified column.
    """
    try:
        sheets_client = get_sheets_client()
        ai_processor = get_ai_processor()
        
        # Read all data
        raw_data = sheets_client.read_all_data(request.spreadsheet_id, request.sheet_name)
        
        if not raw_data or len(raw_data) < request.start_row:
            raise HTTPException(status_code=400, detail="Spreadsheet is empty or has no data rows")
        
        # Get column index (A=0, B=1, etc.)
        text_col_idx = ord(request.text_column.upper()) - ord('A')
        
        # Extract feedback texts (skip header row)
        feedback_texts = []
        for i, row in enumerate(raw_data):
            if i < request.start_row - 1:  # Skip header rows
                continue
            if len(row) > text_col_idx and row[text_col_idx].strip():
                feedback_texts.append({
                    "row_num": i + 1,  # 1-indexed for sheets
                    "text": row[text_col_idx]
                })
        
        if not feedback_texts:
            raise HTTPException(status_code=400, detail="No feedback text found in the specified column")
        
        # Generate summaries using AI
        summaries = []
        for item in feedback_texts:
            # Create a focused prompt for each feedback
            response = ai_processor.client.chat.completions.create(
                model=ai_processor.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a feedback analyst. Summarize the given customer feedback "
                            "in a brief, actionable format (1-2 sentences max). "
                            "Identify the sentiment (Positive/Negative/Neutral) and key issue/praise."
                        )
                    },
                    {
                        "role": "user",
                        "content": f"Summarize this feedback:\n\n\"{item['text']}\""
                    }
                ],
                temperature=0.3,
                max_tokens=100
            )
            summary = response.choices[0].message.content.strip()
            summaries.append({
                "row": item["row_num"],
                "original": item["text"],
                "summary": summary
            })
        
        # Write summaries back to the sheet
        for item in summaries:
            cell = f"{request.summary_column}{item['row']}"
            worksheet = sheets_client.get_worksheet(request.spreadsheet_id, request.sheet_name)
            worksheet.update_acell(cell, item["summary"])
        
        return {
            "success": True,
            "processed_count": len(summaries),
            "summaries": summaries,
            "message": f"Successfully summarized {len(summaries)} feedback entries"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# Run Server
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
