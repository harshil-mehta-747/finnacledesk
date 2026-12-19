"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input model for get_my_expense_claims - accepts no fields."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the authenticated employee's expense claims.
    
    Returns a JSON list of the employee's expense claims, sorted newest first by expense_date.
    Takes no input - returns claims for the authenticated employee only.
    
    Each claim includes:
    - claim_id: claim identifier (e.g., "EXP-0031")
    - employee_id: who submitted it (e.g., "E012")
    - expense_date: when the expense occurred (YYYY-MM-DD format, e.g., "2026-12-02")
    - vendor: where the expense was made (e.g., "Cafe Aroma")
    - category: expense type (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: cost in rupees as a number (e.g., 1840.00)
    - status: approval status (e.g., "approved", "pending")
    - decided_by: who/what approved it (e.g., "AUTO-001", empty if pending)
    - submitted_on: when submitted (YYYY-MM-DD format)
    """
    # Read who is asking from the system (never from the model)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("No asker identified - authentication required")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read claims from CSV
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Filter to this employee's claims only
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Sort newest first by expense_date
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Format amounts as floats
    for claim in my_claims:
        claim["amount"] = float(claim["amount"])
    
    # Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
