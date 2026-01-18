# 🚀 Quick Start Guide

## Installation & Setup (5 minutes)

### Step 1: Install Dependencies

```bash
cd c:\Users\mlame\Documents\LEWA
pip install -r requirements.txt
```

This installs:
- `requests`, `python-dotenv` (API client)
- `langgraph`, `langchain-core`, `langchain-openai` (AI agent)
- `pydantic` (validation)
- `pytest`, `responses` (testing)

### Step 2: Configure Credentials

```bash
copy .env.example .env
```

Edit `.env` file:

```env
# EarthRanger credentials
EARTHRANGER_DOMAIN=sandbox
EARTHRANGER_TOKEN=your_earthranger_token_here

# OpenAI API key  
OPENAI_API_KEY=your_openai_key_here
```

**Get EarthRanger Token:**
1. Visit `https://sandbox.pamdas.org/admin` (or your domain)
2. Go to Authentication Tokens
3. Create new token or copy existing

**Get OpenAI Key:**
1. Visit https://platform.openai.com/api-keys
2. Create new API key
3. Copy to `.env`

### Step 3: Test Connection

```bash
# Test EarthRanger API connectivity
python test_earthranger_api.py
```

You should see:
```
🚀 EarthRanger API Test Suite
🌍 Testing server: https://sandbox.pamdas.org/api/v1.0
✅ Test suite completed!
```

### Step 4: Run Unit Tests

```bash
pytest tests/ -v
```

Expected output:
```
tests/test_earthranger_client.py::TestClientInitialization::test_init_with_env_vars PASSED
tests/test_earthranger_client.py::TestGetVersion::test_get_version_success PASSED
...
==================== 20 passed in 0.5s ====================
```

## Using the AI Agent

### Single Query Mode

```bash
python -m agent.cli "What subjects are being tracked?"
```

Example output:
```
🌍 EarthRanger AI Agent
================================================================================
📝 Query: What subjects are being tracked?

🤖 Processing...

🔧 Calling tool: list_subjects
📊 Tool result: {"total_count": 12, "subjects": [...]}

================================================================================
✅ Final Response:
================================================================================

Currently tracking 12 subjects:
- 5 elephants (Elephant 1, Elephant 2, ...)
- 3 rhinos (Rhino Alpha, Rhino Beta, ...)
- 4 patrol vehicles (Patrol-1, Patrol-2, ...)
```

### Interactive Mode

```bash
python -m agent.cli --interactive
```

Then chat naturally:
```
You: How many elephants are tracked?
Agent: There are 5 elephants currently tracked...

You: Show me recent events for them
🔧 Using tool: list_events
Agent: Here are the recent events...

You: exit
👋 Goodbye!
```

### With Conversation Memory

```bash
# First query - creates a thread
python -m agent.cli --thread-id session-1 "List all subjects"

# Follow-up query - remembers context
python -m agent.cli --thread-id session-1 "How many are elephants?"
```

The agent remembers previous context within the same thread!

## Example Queries

### Wildlife Monitoring
```bash
python -m agent.cli "How many wildlife subjects are tracked?"
python -m agent.cli "Show me GPS data for Elephant 1"
python -m agent.cli "Which animals have GPS collars?"
```

### Event Analysis
```bash
python -m agent.cli "List recent wildlife sighting events"
python -m agent.cli "Show me fence breach reports from this week"
python -m agent.cli "What types of events can be reported?"
```

### Alert Management
```bash
python -m agent.cli "What alert rules are configured?"
python -m agent.cli "Show me active alerts for rhinos"
```

### Device/Source Management
```bash
python -m agent.cli "List all tracking devices"
python -m agent.cli "Which GPS collars are offline?"
python -m agent.cli "Show sources for subject ID abc123"
```

### System Info
```bash
python -m agent.cli "What version is the EarthRanger system?"
python -m agent.cli "Show my user profile and permissions"
```

## Advanced Options

### Use GPT-4 (more capable, higher cost)

```bash
python -m agent.cli --model gpt-4o "Analyze wildlife movement trends"
```

### Disable Streaming (faster for simple queries)

```bash
python -m agent.cli --no-stream "Get system version"
```

### Get Help

```bash
python -m agent.cli --help
```

## Troubleshooting

### "EARTHRANGER_TOKEN not set"
- Make sure you created `.env` file from `.env.example`
- Check token value is correct (no spaces, quotes)

### "OPENAI_API_KEY not set"
- Add your OpenAI key to `.env` file
- Verify key is active at https://platform.openai.com

### "Authentication failed"
- Token may be expired - regenerate in admin portal
- Check correct domain in `EARTHRANGER_DOMAIN`

### Import errors
```bash
pip install -r requirements.txt --upgrade
```

### Tests failing
```bash
# Unit tests should work without credentials
pytest tests/ -v

# Manual API test needs valid credentials
python test_earthranger_api.py
```

## What's Next?

✅ **Phase 1 & 2 Complete**: API client + Read-only agent working

🔜 **Phase 3 - Coming Soon**: Write operations with Human-in-the-Loop approval
- Create events: `"Create a wildlife sighting event for rhino at coordinates..."`
- Create observations: `"Log GPS point for Elephant 1 at..."`
- Approval workflow before any write operation

🔜 **Phase 4 - Optional**: FastAPI server for HTTP access
- Web UI integration
- Slack/Teams bot interface
- Multi-user support

## Need Help?

- Check `README.md` for detailed documentation
- See EarthRanger docs: https://support.earthranger.com
- Review `agent/tools.py` for available agent tools
- Inspect `earthranger_client.py` for API methods
