"""
Google Sheets Client
Handles all interactions with Google Sheets API using service account credentials.
"""

import os
from pathlib import Path
from typing import Any, Optional

import gspread
from google.oauth2.service_account import Credentials


class SheetsClient:
    """Client for interacting with Google Sheets."""
    
    SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    
    def __init__(self, credentials_path: Optional[str] = None):
        """
        Initialize the Sheets client.
        
        Args:
            credentials_path: Path to service account JSON file.
                            Defaults to 'service_account.json' in project root.
        """
        if credentials_path is None:
            # Default to service_account.json in project root
            project_root = Path(__file__).parent.parent
            credentials_path = str(project_root / "service_account.json")
        
        self.credentials_path = credentials_path
        self._client: Optional[gspread.Client] = None
    
    @property
    def client(self) -> gspread.Client:
        """Get or create the gspread client."""
        if self._client is None:
            credentials = Credentials.from_service_account_file(
                self.credentials_path,
                scopes=self.SCOPES
            )
            self._client = gspread.authorize(credentials)
        return self._client
    
    def open_spreadsheet(self, spreadsheet_id: str) -> gspread.Spreadsheet:
        """
        Open a spreadsheet by its ID.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet (from the URL).
        
        Returns:
            The opened Spreadsheet object.
        """
        return self.client.open_by_key(spreadsheet_id)
    
    def open_spreadsheet_by_url(self, url: str) -> gspread.Spreadsheet:
        """
        Open a spreadsheet by its URL.
        
        Args:
            url: The full URL of the spreadsheet.
        
        Returns:
            The opened Spreadsheet object.
        """
        return self.client.open_by_url(url)
    
    def get_worksheet(
        self, 
        spreadsheet_id: str, 
        sheet_name: Optional[str] = None,
        sheet_index: int = 0
    ) -> gspread.Worksheet:
        """
        Get a specific worksheet from a spreadsheet.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            sheet_name: Name of the worksheet. If None, uses sheet_index.
            sheet_index: Index of the worksheet (0-based). Default is first sheet.
        
        Returns:
            The Worksheet object.
        """
        spreadsheet = self.open_spreadsheet(spreadsheet_id)
        
        if sheet_name:
            return spreadsheet.worksheet(sheet_name)
        return spreadsheet.get_worksheet(sheet_index)
    
    def read_all_data(
        self, 
        spreadsheet_id: str, 
        sheet_name: Optional[str] = None
    ) -> list[list[Any]]:
        """
        Read all data from a worksheet.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            sheet_name: Name of the worksheet. If None, uses first sheet.
        
        Returns:
            All data as a list of rows (each row is a list of cell values).
        """
        worksheet = self.get_worksheet(spreadsheet_id, sheet_name)
        return worksheet.get_all_values()
    
    def read_as_dicts(
        self, 
        spreadsheet_id: str, 
        sheet_name: Optional[str] = None
    ) -> list[dict[str, Any]]:
        """
        Read data as a list of dictionaries (first row as headers).
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            sheet_name: Name of the worksheet. If None, uses first sheet.
        
        Returns:
            Data as a list of dictionaries with header keys.
        """
        worksheet = self.get_worksheet(spreadsheet_id, sheet_name)
        return worksheet.get_all_records()
    
    def write_data(
        self,
        spreadsheet_id: str,
        data: list[list[Any]],
        sheet_name: Optional[str] = None,
        start_cell: str = "A1",
        clear_first: bool = False
    ) -> None:
        """
        Write data to a worksheet.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            data: Data to write (list of rows).
            sheet_name: Name of the worksheet. If None, uses first sheet.
            start_cell: Starting cell for the data (e.g., "A1").
            clear_first: If True, clears the worksheet before writing.
        """
        worksheet = self.get_worksheet(spreadsheet_id, sheet_name)
        
        if clear_first:
            worksheet.clear()
        
        worksheet.update(start_cell, data)
    
    def append_rows(
        self,
        spreadsheet_id: str,
        rows: list[list[Any]],
        sheet_name: Optional[str] = None
    ) -> None:
        """
        Append rows to the end of a worksheet.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            rows: Rows to append (list of rows).
            sheet_name: Name of the worksheet. If None, uses first sheet.
        """
        worksheet = self.get_worksheet(spreadsheet_id, sheet_name)
        worksheet.append_rows(rows)
    
    def update_cell(
        self,
        spreadsheet_id: str,
        row: int,
        col: int,
        value: Any,
        sheet_name: Optional[str] = None
    ) -> None:
        """
        Update a single cell.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            row: Row number (1-indexed).
            col: Column number (1-indexed).
            value: Value to set.
            sheet_name: Name of the worksheet. If None, uses first sheet.
        """
        worksheet = self.get_worksheet(spreadsheet_id, sheet_name)
        worksheet.update_cell(row, col, value)
    
    def get_cell_value(
        self,
        spreadsheet_id: str,
        cell: str,
        sheet_name: Optional[str] = None
    ) -> Any:
        """
        Get the value of a specific cell.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            cell: Cell reference (e.g., "A1", "B2").
            sheet_name: Name of the worksheet. If None, uses first sheet.
        
        Returns:
            The cell value.
        """
        worksheet = self.get_worksheet(spreadsheet_id, sheet_name)
        return worksheet.acell(cell).value
    
    def create_spreadsheet(self, title: str) -> gspread.Spreadsheet:
        """
        Create a new spreadsheet.
        
        Args:
            title: Title of the new spreadsheet.
        
        Returns:
            The created Spreadsheet object.
        """
        return self.client.create(title)
    
    def share_spreadsheet(
        self,
        spreadsheet_id: str,
        email: str,
        role: str = "reader",
        notify: bool = True
    ) -> None:
        """
        Share a spreadsheet with a user.
        
        Args:
            spreadsheet_id: The ID of the spreadsheet.
            email: Email address to share with.
            role: Permission role ('reader', 'writer', 'owner').
            notify: Whether to send a notification email.
        """
        spreadsheet = self.open_spreadsheet(spreadsheet_id)
        spreadsheet.share(email, perm_type="user", role=role, notify=notify)


# Singleton instance for convenience
_default_client: Optional[SheetsClient] = None


def get_sheets_client() -> SheetsClient:
    """Get the default sheets client instance."""
    global _default_client
    if _default_client is None:
        _default_client = SheetsClient()
    return _default_client
