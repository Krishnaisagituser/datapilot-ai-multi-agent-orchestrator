from pydantic import BaseModel
from langchain_core.messages import AnyMessage
from typing import Literal

class WebberAgent_Schema(BaseModel):
    """Schema for webber agent"""
    messages: list[AnyMessage]


class datalakeAgent_Schema(BaseModel):
    """Schema for datalake agent"""
    messages: list[AnyMessage]

class InsightsAnalystAgent_Schema(BaseModel):
    """Schema for insights analyst agent"""
    messages: list[AnyMessage]

class MainAgent_Schema(BaseModel):
    messages: list[AnyMessage]
    route: Literal["datalake", "analyst", "web", "pseudo"]  