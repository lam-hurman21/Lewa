"""
EarthRanger API Client
Reusable client for EarthRanger API with typed request helpers
"""

import os
import requests
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv


class EarthRangerError(Exception):
    """Base exception for EarthRanger API errors"""
    pass


class AuthenticationError(EarthRangerError):
    """Raised when authentication fails"""
    pass


class NotFoundError(EarthRangerError):
    """Raised when resource is not found"""
    pass


class EarthRangerClient:
    """Client for interacting with EarthRanger API"""
    
    def __init__(self, domain: Optional[str] = None, token: Optional[str] = None, load_env: bool = True):
        """
        Initialize EarthRanger API client
        
        Args:
            domain: EarthRanger domain (e.g., 'sandbox'). Defaults to EARTHRANGER_DOMAIN env var.
            token: OAuth2 Bearer token. Defaults to EARTHRANGER_TOKEN env var.
            load_env: Whether to load from .env file (default: True)
        
        Raises:
            ValueError: If token is not provided
        """
        if load_env:
            load_dotenv()
        
        self.domain = domain or os.getenv('EARTHRANGER_DOMAIN', 'sandbox')
        self.token = token or os.getenv('EARTHRANGER_TOKEN')
        self.base_url = f"https://{self.domain}.pamdas.org/api/v1.0"
        
        if not self.token:
            raise ValueError(
                "EARTHRANGER_TOKEN not set. Please configure .env file or pass token parameter."
            )
        
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.token}',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
    
    def _request(
        self, 
        method: str, 
        path: str, 
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make HTTP request to EarthRanger API
        
        Args:
            method: HTTP method (GET, POST, etc.)
            path: API path (should start with /)
            **kwargs: Additional arguments passed to requests
        
        Returns:
            Parsed JSON response
        
        Raises:
            AuthenticationError: On 401 response
            NotFoundError: On 404 response
            EarthRangerError: On other errors
        """
        url = f"{self.base_url}{path}"
        
        try:
            response = self.session.request(method, url, **kwargs)
            
            if response.status_code == 401:
                raise AuthenticationError(
                    "Authentication failed. Check your token and permissions."
                )
            elif response.status_code == 404:
                raise NotFoundError(f"Resource not found: {path}")
            elif response.status_code >= 400:
                raise EarthRangerError(
                    f"API request failed: {response.status_code} - {response.text}"
                )
            
            response.raise_for_status()
            
            # Some endpoints return empty responses
            if not response.content:
                return {}
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            raise EarthRangerError(f"Request failed: {str(e)}")
    
    # ==================== Read-Only Methods ====================
    
    def get_version(self) -> Dict[str, Any]:
        """
        Get EarthRanger system version information
        
        Returns:
            Dictionary with version details
        """
        return self._request('GET', '/status/version')
    
    def get_user_profile(self) -> Dict[str, Any]:
        """
        Get current authenticated user profile
        
        Returns:
            Dictionary with user details (username, permissions, etc.)
        """
        return self._request('GET', '/user/me')
    
    def get_subjects(self, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        List tracked subjects (animals, vehicles, people)
        
        Args:
            params: Optional query parameters (e.g., {'subject_type': 'wildlife'})
        
        Returns:
            List of subject dictionaries
        """
        response = self._request('GET', '/subjects/', params=params)
        # API returns paginated results in 'results' key
        if isinstance(response, dict) and 'results' in response:
            return response['results']
        return response if isinstance(response, list) else []
    
    def get_event_types(self) -> List[Dict[str, Any]]:
        """
        List available event types and their schemas
        
        Returns:
            List of event type definitions
        """
        response = self._request('GET', '/activity/events/eventtypes/')
        return response if isinstance(response, list) else []
    
    def get_events(self, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        List activity events with optional filters
        
        Args:
            params: Optional filters (e.g., {'event_type': 'wildlife_sighting_rep'})
        
        Returns:
            List of event dictionaries
        """
        response = self._request('GET', '/activity/events/', params=params)
        # API returns paginated results in 'results' key
        if isinstance(response, dict) and 'results' in response:
            return response['results']
        return response if isinstance(response, list) else []
    
    def get_alerts(self) -> List[Dict[str, Any]]:
        """
        List all alert rules
        
        Returns:
            List of alert rule dictionaries
        """
        response = self._request('GET', '/activity/alerts/')
        return response if isinstance(response, list) else []
    
    def get_subject_sources(self, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        List subject sources (tracking devices, sensors)
        
        Args:
            params: Optional query parameters
        
        Returns:
            List of subject source dictionaries
        """
        response = self._request('GET', '/subject/sources/', params=params)
        # API returns paginated results in 'results' key
        if isinstance(response, dict) and 'results' in response:
            return response['results']
        return response if isinstance(response, list) else []
    
    def get_observations(self, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Get observations (GPS/telemetry data points)
        
        Args:
            params: Optional filters (e.g., {'subject_id': 'abc123'})
        
        Returns:
            List of observation dictionaries
        """
        response = self._request('GET', '/observations/', params=params)
        # API returns paginated results in 'results' key
        if isinstance(response, dict) and 'results' in response:
            return response['results']
        return response if isinstance(response, list) else []
    
    # ==================== Write Methods (Phase 3) ====================
    
    def create_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new activity event
        
        Args:
            event_data: Event payload with event_type, time, location, event_details
        
        Returns:
            Created event data
        
        Note:
            This is a write operation. Use with caution and validate schema first.
        """
        return self._request('POST', '/activity/events', json=event_data)
    
    def create_observation(self, observation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new observation (GPS/telemetry point)
        
        Args:
            observation_data: Observation payload with location, recorded_at, subject info
        
        Returns:
            Created observation data
        
        Note:
            This is a write operation. Use with caution.
        """
        return self._request('POST', '/observations', json=observation_data)
