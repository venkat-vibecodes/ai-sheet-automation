"""
AI Processor
Handles AI-powered operations on spreadsheet data using OpenAI.
"""

import json
import os
from typing import Any, Optional

from openai import OpenAI
from pydantic import BaseModel


class AIProcessor:
    """Process spreadsheet data using AI."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini"):
        """
        Initialize the AI processor.
        
        Args:
            api_key: OpenAI API key. Defaults to OPENAI_API_KEY env var.
            model: OpenAI model to use. Default is gpt-4o-mini for cost efficiency.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
    
    def analyze_data(
        self, 
        data: list[dict[str, Any]], 
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Analyze spreadsheet data with a custom prompt.
        
        Args:
            data: Spreadsheet data as a list of dictionaries.
            prompt: User prompt describing the analysis to perform.
            system_prompt: Optional system prompt to guide the AI.
        
        Returns:
            AI-generated analysis response.
        """
        if system_prompt is None:
            system_prompt = (
                "You are a data analyst assistant. You analyze spreadsheet data "
                "and provide clear, actionable insights. Be concise and specific."
            )
        
        data_str = json.dumps(data, indent=2, default=str)
        
        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user", 
                "content": f"Here is the spreadsheet data:\n\n```json\n{data_str}\n```\n\n{prompt}"
            }
        ]
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,  # Lower temperature for more consistent analysis
        )
        
        return response.choices[0].message.content
    
    def generate_summary(self, data: list[dict[str, Any]]) -> str:
        """
        Generate a summary of the spreadsheet data.
        
        Args:
            data: Spreadsheet data as a list of dictionaries.
        
        Returns:
            A summary of the data.
        """
        return self.analyze_data(
            data,
            "Provide a brief summary of this data. Include key statistics, "
            "patterns, and any notable observations."
        )
    
    def extract_insights(self, data: list[dict[str, Any]]) -> str:
        """
        Extract actionable insights from the data.
        
        Args:
            data: Spreadsheet data as a list of dictionaries.
        
        Returns:
            Actionable insights from the data.
        """
        return self.analyze_data(
            data,
            "Extract 3-5 actionable insights from this data. Format as a "
            "numbered list with clear recommendations."
        )
    
    def suggest_transformations(self, data: list[dict[str, Any]]) -> str:
        """
        Suggest data transformations or improvements.
        
        Args:
            data: Spreadsheet data as a list of dictionaries.
        
        Returns:
            Suggested transformations.
        """
        return self.analyze_data(
            data,
            "Suggest improvements to this spreadsheet data. Consider: "
            "data cleaning, missing values, formatting, additional columns "
            "that could be calculated, or reorganization suggestions."
        )
    
    def answer_question(
        self, 
        data: list[dict[str, Any]], 
        question: str
    ) -> str:
        """
        Answer a specific question about the data.
        
        Args:
            data: Spreadsheet data as a list of dictionaries.
            question: Question to answer.
        
        Returns:
            Answer to the question.
        """
        return self.analyze_data(
            data,
            f"Answer this question about the data: {question}"
        )
    
    def generate_formula(
        self, 
        data: list[dict[str, Any]], 
        description: str
    ) -> str:
        """
        Generate a Google Sheets formula based on description.
        
        Args:
            data: Sample data to understand the structure.
            description: Description of what the formula should do.
        
        Returns:
            A Google Sheets formula.
        """
        system_prompt = (
            "You are a Google Sheets formula expert. Generate formulas that are "
            "correct, efficient, and well-explained. Always provide the formula "
            "first, then a brief explanation of how it works."
        )
        
        return self.analyze_data(
            data,
            f"Generate a Google Sheets formula that: {description}",
            system_prompt=system_prompt
        )
    
    def categorize_rows(
        self, 
        data: list[dict[str, Any]], 
        categories: list[str],
        criteria: str
    ) -> list[dict[str, Any]]:
        """
        Categorize each row into one of the given categories.
        
        Args:
            data: Spreadsheet data as a list of dictionaries.
            categories: List of category names to assign.
            criteria: Criteria for categorization.
        
        Returns:
            Original data with an added 'ai_category' field.
        """
        system_prompt = (
            "You are a data categorization assistant. For each row, assign "
            "exactly one category from the provided list. Respond with a JSON "
            "array of category assignments in the same order as the input rows."
        )
        
        prompt = (
            f"Categorize each row into one of these categories: {categories}\n\n"
            f"Criteria: {criteria}\n\n"
            f"Respond with ONLY a JSON array of strings, one category per row. "
            f"Example: [\"Category1\", \"Category2\", \"Category1\"]"
        )
        
        response = self.analyze_data(data, prompt, system_prompt=system_prompt)
        
        # Parse the response
        try:
            # Clean up response - extract JSON array
            response = response.strip()
            if response.startswith("```"):
                response = response.split("```")[1]
                if response.startswith("json"):
                    response = response[4:]
            
            categories_result = json.loads(response)
            
            # Add category to each row
            for i, row in enumerate(data):
                if i < len(categories_result):
                    row["ai_category"] = categories_result[i]
                else:
                    row["ai_category"] = "Uncategorized"
            
            return data
        except json.JSONDecodeError:
            # If parsing fails, return original data
            for row in data:
                row["ai_category"] = "Error: Could not categorize"
            return data


# Singleton instance
_default_processor: Optional[AIProcessor] = None


def get_ai_processor() -> AIProcessor:
    """Get the default AI processor instance."""
    global _default_processor
    if _default_processor is None:
        _default_processor = AIProcessor()
    return _default_processor
