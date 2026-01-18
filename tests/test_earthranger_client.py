"""
Unit tests for EarthRangerClient using mocked HTTP responses
"""

import os
import pytest
import responses
from earthranger_client import (
    EarthRangerClient,
    EarthRangerError,
    AuthenticationError,
    NotFoundError
)


@pytest.fixture
def mock_env(monkeypatch):
    """Mock environment variables"""
    monkeypatch.setenv('EARTHRANGER_DOMAIN', 'test')
    monkeypatch.setenv('EARTHRANGER_TOKEN', 'test-token-123')


@pytest.fixture
def client(mock_env):
    """Create test client instance"""
    return EarthRangerClient()


class TestClientInitialization:
    
    def test_init_with_env_vars(self, mock_env):
        """Client should initialize from environment variables"""
        client = EarthRangerClient()
        assert client.domain == 'test'
        assert client.token == 'test-token-123'
        assert client.base_url == 'https://test.pamdas.org/api/v1.0'
        assert client.session.headers['Authorization'] == 'Bearer test-token-123'
    
    def test_init_with_params(self):
        """Client should accept domain and token as parameters"""
        client = EarthRangerClient(domain='custom', token='custom-token')
        assert client.domain == 'custom'
        assert client.token == 'custom-token'
        assert client.base_url == 'https://custom.pamdas.org/api/v1.0'
    
    def test_init_missing_token(self, monkeypatch):
        """Client should raise ValueError when token is missing"""
        monkeypatch.delenv('EARTHRANGER_TOKEN', raising=False)
        with pytest.raises(ValueError, match="EARTHRANGER_TOKEN not set"):
            EarthRangerClient(domain='test', load_env=False)


class TestGetVersion:
    
    @responses.activate
    def test_get_version_success(self, client):
        """Should return version information"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/status/version',
            json={'version': '2.0', 'release': '2024.10.1'},
            status=200
        )
        
        result = client.get_version()
        assert result['version'] == '2.0'
        assert result['release'] == '2024.10.1'


class TestGetUserProfile:
    
    @responses.activate
    def test_get_user_profile_success(self, client):
        """Should return user profile data"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/user/me',
            json={
                'username': 'test_user',
                'email': 'test@example.com',
                'is_superuser': False
            },
            status=200
        )
        
        result = client.get_user_profile()
        assert result['username'] == 'test_user'
        assert result['email'] == 'test@example.com'


class TestGetSubjects:
    
    @responses.activate
    def test_get_subjects_success(self, client):
        """Should return list of subjects"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/subjects/',
            json={
                'results': [
                    {'id': '1', 'name': 'Elephant 1', 'subject_type': 'wildlife'},
                    {'id': '2', 'name': 'Vehicle 1', 'subject_type': 'vehicle'}
                ]
            },
            status=200
        )
        
        result = client.get_subjects()
        assert len(result) == 2
        assert result[0]['name'] == 'Elephant 1'
        assert result[1]['subject_type'] == 'vehicle'
    
    @responses.activate
    def test_get_subjects_with_params(self, client):
        """Should pass query parameters correctly"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/subjects/',
            json={'results': []},
            status=200
        )
        
        client.get_subjects(params={'subject_type': 'wildlife'})
        
        assert len(responses.calls) == 1
        assert 'subject_type=wildlife' in responses.calls[0].request.url


class TestGetEventTypes:
    
    @responses.activate
    def test_get_event_types_success(self, client):
        """Should return list of event types"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/activity/events/eventtypes/',
            json=[
                {'value': 'wildlife_sighting_rep', 'display': 'Wildlife Sighting'},
                {'value': 'fence_rep', 'display': 'Fence Report'}
            ],
            status=200
        )
        
        result = client.get_event_types()
        assert len(result) == 2
        assert result[0]['value'] == 'wildlife_sighting_rep'


class TestGetEvents:
    
    @responses.activate
    def test_get_events_success(self, client):
        """Should return list of events"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/activity/events/',
            json={
                'results': [
                    {'id': 'evt1', 'event_type': 'wildlife_sighting_rep'},
                    {'id': 'evt2', 'event_type': 'fence_rep'}
                ]
            },
            status=200
        )
        
        result = client.get_events()
        assert len(result) == 2
        assert result[0]['id'] == 'evt1'


class TestGetAlerts:
    
    @responses.activate
    def test_get_alerts_success(self, client):
        """Should return list of alert rules"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/activity/alerts/',
            json=[
                {'id': 'alert1', 'name': 'Rhino proximity alert'},
                {'id': 'alert2', 'name': 'Fence breach alert'}
            ],
            status=200
        )
        
        result = client.get_alerts()
        assert len(result) == 2
        assert result[0]['name'] == 'Rhino proximity alert'


class TestGetSubjectSources:
    
    @responses.activate
    def test_get_subject_sources_success(self, client):
        """Should return list of subject sources"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/subject/sources/',
            json={
                'results': [
                    {'id': 'src1', 'manufacturer_id': 'GPS001'},
                    {'id': 'src2', 'manufacturer_id': 'GPS002'}
                ]
            },
            status=200
        )
        
        result = client.get_subject_sources()
        assert len(result) == 2
        assert result[0]['manufacturer_id'] == 'GPS001'


class TestGetObservations:
    
    @responses.activate
    def test_get_observations_success(self, client):
        """Should return list of observations"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/observations/',
            json={
                'results': [
                    {'id': 'obs1', 'location': {'latitude': -1.0, 'longitude': 36.0}},
                    {'id': 'obs2', 'location': {'latitude': -1.1, 'longitude': 36.1}}
                ]
            },
            status=200
        )
        
        result = client.get_observations()
        assert len(result) == 2
        assert result[0]['location']['latitude'] == -1.0


class TestErrorHandling:
    
    @responses.activate
    def test_authentication_error(self, client):
        """Should raise AuthenticationError on 401 response"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/user/me',
            status=401
        )
        
        with pytest.raises(AuthenticationError, match="Authentication failed"):
            client.get_user_profile()
    
    @responses.activate
    def test_not_found_error(self, client):
        """Should raise NotFoundError on 404 response"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/nonexistent',
            status=404
        )
        
        with pytest.raises(NotFoundError, match="Resource not found"):
            client._request('GET', '/nonexistent')
    
    @responses.activate
    def test_server_error(self, client):
        """Should raise EarthRangerError on 5xx response"""
        responses.add(
            responses.GET,
            'https://test.pamdas.org/api/v1.0/user/me',
            status=500,
            body='Internal Server Error'
        )
        
        with pytest.raises(EarthRangerError, match="API request failed: 500"):
            client.get_user_profile()


class TestWriteMethods:
    
    @responses.activate
    def test_create_event_success(self, client):
        """Should create event and return result"""
        responses.add(
            responses.POST,
            'https://test.pamdas.org/api/v1.0/activity/events',
            json={'id': 'new-evt', 'event_type': 'test_event'},
            status=201
        )
        
        event_data = {
            'event_type': 'test_event',
            'time': '2024-10-14T12:00:00Z',
            'location': {'latitude': -1.0, 'longitude': 36.0}
        }
        
        result = client.create_event(event_data)
        assert result['id'] == 'new-evt'
        assert len(responses.calls) == 1
        assert responses.calls[0].request.method == 'POST'
    
    @responses.activate
    def test_create_observation_success(self, client):
        """Should create observation and return result"""
        responses.add(
            responses.POST,
            'https://test.pamdas.org/api/v1.0/observations',
            json={'id': 'new-obs', 'subject_id': 'subj1'},
            status=201
        )
        
        obs_data = {
            'location': {'lat': -1.0, 'lon': 36.0},
            'recorded_at': '2024-10-14T12:00:00Z',
            'manufacturer_id': 'GPS001'
        }
        
        result = client.create_observation(obs_data)
        assert result['id'] == 'new-obs'
        assert len(responses.calls) == 1
        assert responses.calls[0].request.method == 'POST'
