"""MCP tool indirection layer.

This module is the single import point for MCP tool loading.
Tests patch `mcp_tools.get_mcp_tools` to inject mock tools.
Production code uses the Agent Gateway via mcp_providers.agw.
"""
from mcp_providers.agw import get_mcp_tools

__all__ = ["get_mcp_tools"]
