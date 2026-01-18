# EarthRanger LangGraph AI Agent

An intelligent AI agent for wildlife conservation monitoring with EarthRanger, built with LangGraph and LangChain.

## 📋 Prerequisites

- Python 3.9 or higher
- EarthRanger account with API access
- OAuth2 Bearer Token
- OpenAI API key (for the AI agent)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:

```bash
copy .env.example .env
```

Edit `.env` and add your credentials:

```env
EARTHRANGER_DOMAIN=your_domain  # e.g., sandbox, yourdomain, etc.
EARTHRANGER_TOKEN=your_token_here
OPENAI_API_KEY=your_openai_key_here
```

#### 🔑 Getting Your API Token

1. Log in to your EarthRanger admin portal: `https://{your_domain}.pamdas.org/admin`
2. Navigate to **Authentication Tokens** section
3. Create a new token or use an existing one
4. Copy the token to your `.env` file

See: [Create Authentication Token Guide](https://support.earthranger.com/step-17-integrations-api-data-exports/creating-an-authentication-token)

### 3. Run Tests

Run the unit tests:

```bash
pytest tests/ -v
```

Or run the manual API tester (requires valid credentials):

```bash
python test_earthranger_api.py
```

### 4. Use the AI Agent

**Single Query:**
```bash
python -m agent.cli "What subjects are currently being tracked?"
```

**Interactive Mode:**
```bash
python -m agent.cli --interactive
```

**With Conversation Memory:**
```bash
python -m agent.cli --thread-id session-1 "Show me recent wildlife events"
python -m agent.cli --thread-id session-1 "What about rhinos specifically?"
```

## 🤖 AI Agent Capabilities

The LangGraph agent provides natural language interface to EarthRanger:

### Available Tools (Read-Only)
- 🔍 **System Version** - Check API version and system status
- 👤 **User Profile** - Get authenticated user details
- 🦁 **List Subjects** - Query tracked entities (animals, vehicles, people)
- 📋 **Event Types** - Discover available event schemas
- 📅 **List Events** - Search activity events with filters
- 🔔 **List Alerts** - View configured alert rules
- 📡 **Subject Sources** - Query tracking devices and sensors
- 🛰️ **Observations** - Get GPS/telemetry data points

### Example Queries

```bash
# Wildlife monitoring
python -m agent.cli "How many elephants are being tracked?"

# Event analysis
python -m agent.cli "Show me recent fence breach events"

# Alert management
python -m agent.cli "What alert rules are configured?"

# Device status
python -m agent.cli "List all GPS collars and their status"

# Complex analysis
python -m agent.cli "Analyze wildlife movement patterns in the last week"
```

## 📊 Architecture

```
┌─────────────────────────────────────────────────────┐
│                  CLI / User Input                   │
└─────────────────────┬───────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────┐
│              LangGraph ReAct Agent                  │
│  ┌─────────────┐         ┌──────────────────────┐  │
│  │  Agent LLM  │◄────────┤  EarthRanger Tools   │  │
│  │  (GPT-4o)   │────────►│  (8 read-only tools) │  │
│  └─────────────┘         └──────────┬───────────┘  │
└─────────────────────────────────────┼───────────────┘
                                      │
┌─────────────────────────────────────▼───────────────┐
│            EarthRangerClient (API)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ Auth &   │  │ Request  │  │ Error Handling   │  │
│  │ Session  │  │ Helpers  │  │ & Validation     │  │
│  └──────────┘  └──────────┘  └──────────────────┘  │
└─────────────────────────────────────┬───────────────┘
                                      │
┌─────────────────────────────────────▼───────────────┐
│         EarthRanger REST API                        │
│         https://{domain}.pamdas.org/api/v1.0        │
└─────────────────────────────────────────────────────┘
```

## 📚 API Testing

The project includes comprehensive testing:

### Unit Tests (Mocked HTTP)
```bash
pytest tests/test_earthranger_client.py -v
```

### Manual API Tests (Live)
```bash
python test_earthranger_api.py
```

**Note**: Write operations (create_event, create_observation) are disabled by default. Uncomment in `test_earthranger_api.py` to test with caution.

## 🔧 Advanced Usage

### Use the Tester Class Programmatically

```python
from test_earthranger_api import EarthRangerAPITester

# Initialize
tester = EarthRangerAPITester()

# Get subjects with filters
result = tester.test_get_subjects(params={
    'subject_type': 'wildlife'
})

# Get events from last 7 days
result = tester.test_get_events(params={
    'filter': '{"date_range":{"lower":"2024-01-01"}}'
})
```

### Create Custom Tests

```python
# Create observation
observation = {
    "location": {"lat": 47.6062, "lon": -122.3321},
    "recorded_at": "2024-01-01T12:00:00Z",
    "manufacturer_id": "DEVICE_123",
    "subject_name": "Elephant 5",
    "subject_type": "wildlife",
    "source_type": "tracking_device"
}
result = tester.test_create_observation(observation)
```

## 📖 API Documentation

- **Interactive API Docs**: `https://{your_domain}.pamdas.org/api/v1.0/docs/interactive/`
- **Full REST API Docs**: `https://{your_domain}.pamdas.org/api/v1.0/docs/`
- **Python Client Library**: [er-client on GitHub](https://github.com/PADAS/er-client)
- **Support Articles**: [EarthRanger API Documentation](https://support.earthranger.com/step-17-integrations-api-data-exports/earthranger-api)

## 📁 Project Structure

```
LEWA/
├── agent/                        # LangGraph AI agent
│   ├── __init__.py
│   ├── state.py                  # Agent state definition
│   ├── tools.py                  # EarthRanger tools (8 read-only)
│   ├── app.py                    # Agent creation & config
│   └── cli.py                    # CLI runner with streaming
├── tests/                        # Unit tests
│   ├── __init__.py
│   └── test_earthranger_client.py  # Mocked API tests
├── Context files/                # Documentation & planning
│   ├── EarthRanger API Documentation.yaml
│   ├── execution plan
│   └── LangGraph guides
├── .env                          # Your credentials (DO NOT COMMIT)
├── .env.example                  # Template for credentials
├── .gitignore                    # Git ignore rules
├── requirements.txt              # Python dependencies
├── earthranger_client.py         # Reusable API client
├── test_earthranger_api.py       # Manual API tester
└── README.md                     # This file
```

## 🛡️ Security Notes

- **Never commit your `.env` file** - it contains sensitive tokens
- Tokens should be rotated periodically
- Use read-only tokens for testing when possible
- Store tokens securely

## ⚠️ Troubleshooting

### Authentication Error (401)
- Verify your token is correct in `.env`
- Check token hasn't expired
- Ensure token has necessary permissions

### Domain Not Found (404)
- Verify `EARTHRANGER_DOMAIN` is correct
- Full URL should be: `https://{domain}.pamdas.org`

### Import Error
- Run: `pip install -r requirements.txt`
- Ensure Python 3.7+ is installed

## 📝 Next Steps

1. **Explore the API**: Use interactive docs at your server
2. **Review Event Types**: Check Admin > Activity > Event Types for available schemas
3. **Test Write Operations**: Uncomment create functions after understanding the schemas
4. **Build Integrations**: Use this as a foundation for custom integrations

## 🤝 Support

- [EarthRanger Support Portal](https://support.earthranger.com)
- [GitHub Issues - er-client](https://github.com/PADAS/er-client/issues)
