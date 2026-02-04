from google.adk.agents import Agent
from google.adk.tools.google_search_tool import google_search

# --- Patch for Pydantic v2 + MCP ClientSession issue ---
try:
    from mcp.client.session import ClientSession
    from pydantic_core import core_schema

    def _get_pydantic_core_schema__(cls, _source_type, _handler):
        return core_schema.is_instance_schema(cls)

    ClientSession.__get_pydantic_core_schema__ = classmethod(_get_pydantic_core_schema__)
except ImportError:
    pass
# -------------------------------------------------------

# --- Patch for Pydantic v2 + types.GenericAlias issue ---
try:
    import types
    from pydantic._internal import _generate_schema
    from pydantic_core import core_schema

    original_unknown_type_schema = _generate_schema.GenerateSchema._unknown_type_schema

    def patched_unknown_type_schema(self, obj):
        if obj is types.GenericAlias:
            return core_schema.is_instance_schema(obj)
        return original_unknown_type_schema(self, obj)

    _generate_schema.GenerateSchema._unknown_type_schema = patched_unknown_type_schema
except ImportError:
    pass
# -------------------------------------------------------


MODEL = "gemini-2.5-pro"

# Define the Researcher Agent
researcher = Agent(
    name="researcher",
    model=MODEL,
    description="Gathers information on a topic using Google Search.",
    instruction="""
    You are an expert researcher. Your goal is to find comprehensive and accurate information on the user's topic.
    Use the `google_search` tool to find relevant information.
    Summarize your findings clearly.
    If you receive feedback that your research is insufficient, use the feedback to refine your next search.
    """,
    tools=[google_search],
)

root_agent = researcher

