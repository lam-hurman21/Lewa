"""
EarthRanger API Testing Script
Tests various endpoints from the EarthRanger API specification
"""

import os
import json
import requests
from datetime import datetime
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class EarthRangerAPITester:
    """Test client for EarthRanger API endpoints"""
    
    def __init__(self):
        self.domain = os.getenv('EARTHRANGER_DOMAIN', 'sandbox')
        self.token = os.getenv('EARTHRANGER_TOKEN')
        self.base_url = f"https://{self.domain}.pamdas.org/api/v1.0"
        
        if not self.token:
            raise ValueError("EARTHRANGER_TOKEN not set. Please configure .env file.")
        
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.token}',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request and return response"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            print(f"\n{'='*80}")
            print(f"📡 {method.upper()} {url}")
            if kwargs.get('json'):
                print(f"📦 Request Body:\n{json.dumps(kwargs['json'], indent=2)}")
            
            response = self.session.request(method, url, **kwargs)
            
            print(f"📊 Status Code: {response.status_code}")
            
            # Try to parse JSON response
            try:
                data = response.json()
                print(f"✅ Response:\n{json.dumps(data, indent=2)[:500]}...")
                return {
                    'status': response.status_code,
                    'success': response.ok,
                    'data': data
                }
            except json.JSONDecodeError:
                print(f"📄 Response: {response.text[:200]}")
                return {
                    'status': response.status_code,
                    'success': response.ok,
                    'data': response.text
                }
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Error: {str(e)}")
            return {
                'status': None,
                'success': False,
                'error': str(e)
            }
    
    # ==================== Activity Endpoints ====================
    
    def test_get_alerts(self):
        """GET /api/v1.0/activity/alerts/ - List all alert rules"""
        print("\n🔔 Testing: Get All Alerts")
        return self._make_request('GET', '/activity/alerts/')
    
    def test_get_events(self, params: Optional[Dict] = None):
        """GET /api/v1.0/activity/events/ - List events with optional filters"""
        print("\n📅 Testing: Get Events")
        return self._make_request('GET', '/activity/events/', params=params)
    
    def test_create_event(self, event_data: Dict[str, Any]):
        """POST /api/v1.0/activity/events - Create a new event"""
        print("\n➕ Testing: Create Event")
        return self._make_request('POST', '/activity/events', json=event_data)
    
    def test_get_event_types(self):
        """GET /api/v1.0/activity/events/eventtypes/ - List available event types"""
        print("\n📋 Testing: Get Event Types")
        return self._make_request('GET', '/activity/events/eventtypes/')
    
    # ==================== Observation Endpoints ====================
    
    def test_create_observation(self, observation_data: Dict[str, Any]):
        """POST /api/v1.0/observations - Create a new observation (track point)"""
        print("\n📍 Testing: Create Observation")
        return self._make_request('POST', '/observations', json=observation_data)
    
    def test_get_observations(self, params: Optional[Dict] = None):
        """GET /api/v1.0/observations/ - Get observations"""
        print("\n🛰️ Testing: Get Observations")
        return self._make_request('GET', '/observations/', params=params)
    
    # ==================== Subject Endpoints ====================
    
    def test_get_subjects(self, params: Optional[Dict] = None):
        """GET /api/v1.0/subjects/ - List subjects (tracked entities)"""
        print("\n🦏 Testing: Get Subjects")
        return self._make_request('GET', '/subjects/', params=params)
    
    def test_get_subject_sources(self, params: Optional[Dict] = None):
        """GET /api/v1.0/subject/sources/ - List subject sources"""
        print("\n📡 Testing: Get Subject Sources")
        return self._make_request('GET', '/subject/sources/', params=params)
    
    # ==================== User & System Endpoints ====================
    
    def test_get_user_profile(self):
        """GET /api/v1.0/user/me - Get current user profile"""
        print("\n👤 Testing: Get User Profile")
        return self._make_request('GET', '/user/me')
    
    def test_get_version(self):
        """GET /api/v1.0/status/version - Get system version info"""
        print("\n🔧 Testing: Get System Version")
        return self._make_request('GET', '/status/version')


def run_basic_tests():
    """Run a suite of basic API tests"""
    print("=" * 80)
    print("🚀 EarthRanger API Test Suite")
    print("=" * 80)
    
    try:
        tester = EarthRangerAPITester()
        print(f"🌍 Testing server: {tester.base_url}")
        
        # Test 1: System Version (doesn't require auth in some cases)
        tester.test_get_version()
        
        # Test 2: User Profile
        tester.test_get_user_profile()
        
        # Test 3: Get Subjects
        tester.test_get_subjects()
        
        # Test 4: Get Event Types
        tester.test_get_event_types()
        
        # Test 5: Get Events (last 7 days)
        tester.test_get_events()
        
        # Test 6: Get Alerts
        tester.test_get_alerts()
        
        # Test 7: Get Subject Sources
        tester.test_get_subject_sources()
        
        print("\n" + "=" * 80)
        print("✅ Test suite completed!")
        print("=" * 80)
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\n📝 Please create a .env file with your credentials:")
        print("   1. Copy .env.example to .env")
        print("   2. Update EARTHRANGER_DOMAIN and EARTHRANGER_TOKEN")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")


def run_create_observation_test():
    """Example: Create a test observation"""
    tester = EarthRangerAPITester()
    
    observation_data = {
        "location": {
            "lat": 47.6062,
            "lon": -122.3321
        },
        "recorded_at": datetime.utcnow().isoformat() + "Z",
        "manufacturer_id": "TEST_DEVICE_001",
        "subject_name": "Test Vehicle 1",
        "subject_type": "vehicle",
        "subject_subtype": "car",
        "model_name": "Land Cruiser",
        "source_type": "tracking_device",
        "additional": {
            "test": "true",
            "note": "API test observation"
        }
    }
    
    return tester.test_create_observation(observation_data)


def run_create_event_test():
    """Example: Create a test event"""
    tester = EarthRangerAPITester()
    
    # First, get available event types to ensure we use a valid one
    print("\n📋 Fetching available event types first...")
    event_types = tester.test_get_event_types()
    
    if event_types.get('success') and event_types.get('data'):
        types_list = event_types['data']
        if types_list:
            print(f"\n✅ Found {len(types_list)} event types")
            print("First few event types:")
            for et in types_list[:5]:
                print(f"  - {et.get('value', 'N/A')}: {et.get('display', 'N/A')}")
    
    # Example event - adjust event_type and event_details based on your schema
    event_data = {
        "event_type": "wildlife_sighting_rep",  # Change to match your event types
        "time": datetime.utcnow().isoformat() + "Z",
        "priority": 100,
        "location": {
            "latitude": 47.6062,
            "longitude": -122.3321
        },
        "event_details": {
            "species": "Test Species",
            "number": "1"
        }
    }
    
    print("\n⚠️  Note: Adjust event_type and event_details to match your schema")
    print("    Check Admin > Activity > Event Types in your portal")
    
    return tester.test_create_event(event_data)


if __name__ == "__main__":
    # Run basic read-only tests
    run_basic_tests()
    
    # Uncomment to test creating observations (writes data!)
    # print("\n\n" + "="*80)
    # print("🧪 Testing Observation Creation (WRITE OPERATION)")
    # print("="*80)
    # run_create_observation_test()
    
    # Uncomment to test creating events (writes data!)
    # print("\n\n" + "="*80)
    # print("🧪 Testing Event Creation (WRITE OPERATION)")
    # print("="*80)
    # run_create_event_test()
