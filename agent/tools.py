"""
LangChain tools that wrap EarthRangerClient methods
"""

import json
from typing import Optional
from langchain_core.tools import tool
from earthranger_client import EarthRangerClient


def _get_client() -> EarthRangerClient:
    """Create EarthRanger client instance"""
    return EarthRangerClient()


@tool
def get_system_version() -> str:
    """
    Get EarthRanger system version and build information.
    Use this to check system status and API compatibility.
    """
    try:
        client = _get_client()
        result = client.get_version()
        return json.dumps(result, indent=2)
    except Exception as e:
        return f"Error fetching version: {str(e)}"


@tool
def get_current_user() -> str:
    """
    Get current authenticated user profile information.
    Returns username, email, permissions, and account details.
    """
    try:
        client = _get_client()
        result = client.get_user_profile()
        return json.dumps(result, indent=2)
    except Exception as e:
        return f"Error fetching user profile: {str(e)}"


@tool
def list_subjects(subject_type: Optional[str] = None) -> str:
    """
    List tracked subjects (animals, vehicles, people).
    
    Args:
        subject_type: Optional filter by type (e.g., 'wildlife', 'vehicle', 'person')
    
    Returns:
        JSON string with list of subjects including their IDs, names, types, and current locations.
    """
    try:
        client = _get_client()
        params = {'subject_type': subject_type} if subject_type else None
        results = client.get_subjects(params=params)
        
        # Format for readability
        summary = {
            'total_count': len(results),
            'subjects': results[:20]  # Limit to first 20 for context window
        }
        
        if len(results) > 20:
            summary['note'] = f"Showing first 20 of {len(results)} subjects"
        
        return json.dumps(summary, indent=2)
    except Exception as e:
        return f"Error fetching subjects: {str(e)}"


@tool
def list_event_types() -> str:
    """
    List all available event types and their schemas.
    Use this to discover what types of events can be created or searched.
    Returns event type codes, display names, and field definitions.
    """
    try:
        client = _get_client()
        results = client.get_event_types()
        
        # Format for readability
        summary = {
            'total_count': len(results),
            'event_types': [
                {
                    'value': et.get('value'),
                    'display': et.get('display'),
                    'is_collection': et.get('is_collection', False)
                }
                for et in results
            ]
        }
        
        return json.dumps(summary, indent=2)
    except Exception as e:
        return f"Error fetching event types: {str(e)}"


@tool
def list_events(event_type: Optional[str] = None, limit: int = 10) -> str:
    """
    List recent activity events with optional filtering.
    
    Args:
        event_type: Optional filter by event type (e.g., 'wildlife_sighting_rep')
        limit: Maximum number of events to return (default: 10)
    
    Returns:
        JSON string with list of events including type, time, location, and details.
    """
    try:
        client = _get_client()
        params = {}
        if event_type:
            params['event_type'] = event_type
        
        results = client.get_events(params=params)
        
        # Limit results
        limited_results = results[:limit]
        
        summary = {
            'total_returned': len(limited_results),
            'events': [
                {
                    'id': evt.get('id'),
                    'event_type': evt.get('event_type'),
                    'time': evt.get('time'),
                    'location': evt.get('location'),
                    'state': evt.get('state'),
                    'priority': evt.get('priority')
                }
                for evt in limited_results
            ]
        }
        
        return json.dumps(summary, indent=2)
    except Exception as e:
        return f"Error fetching events: {str(e)}"


@tool
def list_alerts() -> str:
    """
    List all configured alert rules.
    Returns alert definitions including conditions, thresholds, and notification settings.
    """
    try:
        client = _get_client()
        results = client.get_alerts()
        
        summary = {
            'total_count': len(results),
            'alerts': results
        }
        
        return json.dumps(summary, indent=2)
    except Exception as e:
        return f"Error fetching alerts: {str(e)}"


@tool
def list_subject_sources(subject_id: Optional[str] = None) -> str:
    """
    List subject sources (tracking devices, GPS collars, sensors).
    
    Args:
        subject_id: Optional filter by subject ID to see devices assigned to specific subject
    
    Returns:
        JSON string with list of sources including manufacturer IDs, types, and status.
    """
    try:
        client = _get_client()
        params = {'subject_id': subject_id} if subject_id else None
        results = client.get_subject_sources(params=params)
        
        summary = {
            'total_count': len(results),
            'sources': results[:20]  # Limit for context window
        }
        
        if len(results) > 20:
            summary['note'] = f"Showing first 20 of {len(results)} sources"
        
        return json.dumps(summary, indent=2)
    except Exception as e:
        return f"Error fetching subject sources: {str(e)}"


@tool
def list_observations(subject_id: Optional[str] = None, limit: int = 10) -> str:
    """
    List recent GPS observations (telemetry data points).
    
    Args:
        subject_id: Optional filter by subject ID
        limit: Maximum number of observations to return (default: 10)
    
    Returns:
        JSON string with observation locations, timestamps, and metadata.
    """
    try:
        client = _get_client()
        params = {}
        if subject_id:
            params['subject_id'] = subject_id
        
        results = client.get_observations(params=params)
        limited_results = results[:limit]
        
        summary = {
            'total_returned': len(limited_results),
            'observations': limited_results
        }
        
        return json.dumps(summary, indent=2)
    except Exception as e:
        return f"Error fetching observations: {str(e)}"


# Collect all tools for agent
EARTHRANGER_TOOLS = [
    get_system_version,
    get_current_user,
    list_subjects,
    list_event_types,
    list_events,
    list_alerts,
    list_subject_sources,
    list_observations,
]
