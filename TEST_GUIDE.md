# 🧪 Chat Test Environment Guide

## Overview

Three testing scripts for different scenarios:

1. **`test_chat.py`** - Full interactive chat test environment
2. **`test_mock_agent.py`** - Test with mock data (no credentials needed)
3. **`test_tools.py`** - Test individual tools

## Quick Start

### Option 1: Interactive Chat (Live APIs)

```bash
python test_chat.py
```

**Requirements**: OPENAI_API_KEY and EARTHRANGER_TOKEN in `.env`

**Features**:
- Interactive chat loop
- Streaming responses
- Conversation memory
- Real API calls

### Option 2: Mock Mode (No Credentials)

```bash
python test_chat.py --mock
```

**Requirements**: None (uses fake responses)

**Use for**:
- Testing agent flow without API costs
- Development without credentials
- Quick logic verification

### Option 3: Test Scenarios

```bash
python test_chat.py --scenarios
```

Runs predefined test scenarios:
1. "What is the system version?"
2. "List all subjects being tracked"
3. "Show me recent events"
4. "What alert rules are configured?"

## Detailed Usage

### test_chat.py

**Interactive Mode:**
```bash
python test_chat.py
```

**Mock Mode (no API keys):**
```bash
python test_chat.py --mock
```

**Single Query:**
```bash
python test_chat.py --query "Show me all elephants"
```

**Custom Thread ID:**
```bash
python test_chat.py --thread-id my-test-session
```

**Run Scenarios:**
```bash
python test_chat.py --scenarios
```

### test_mock_agent.py

Test agent with completely fake data:

```bash
python test_mock_agent.py
```

Output:
```
🧪 Testing Mock Agent (No API Keys Required)
────────────────────────────────────────────────────────────────────────────────
Test 1: List all subjects
────────────────────────────────────────────────────────────────────────────────

🤖 Agent thinking...
🔧 Using tools...

✅ Response: I found 12 subjects being tracked...
```

### test_tools.py

**Test Tool Imports:**
```bash
python test_tools.py --imports-only
```

**Show Tool Schemas:**
```bash
python test_tools.py --schemas
```

**Test Live API Calls:**
```bash
python test_tools.py --live
```
*(Requires EARTHRANGER_TOKEN)*

**Run All Tests:**
```bash
python test_tools.py --all
```

## Comparison

| Feature | test_chat.py | test_chat.py --mock | test_mock_agent.py | test_tools.py |
|---------|--------------|---------------------|-------------------|---------------|
| Needs OpenAI Key | ✅ | ❌ | ❌ | ❌ |
| Needs ER Token | ✅ | ❌ | ❌ | Optional |
| Interactive Chat | ✅ | ✅ | ❌ | ❌ |
| Real API Calls | ✅ | ❌ | ❌ | With --live |
| Test Agent Logic | ✅ | ✅ | ✅ | ❌ |
| Test Individual Tools | ❌ | ❌ | ❌ | ✅ |

## Example Workflows

### 1. Development Without Credentials

```bash
# Test agent flow with mock data
python test_mock_agent.py

# Interactive testing with mock LLM
python test_chat.py --mock
```

### 2. Full Integration Testing

```bash
# Set up credentials first
# Edit .env with OPENAI_API_KEY and EARTHRANGER_TOKEN

# Test tools individually
python test_tools.py --live

# Test full agent
python test_chat.py

# Run predefined scenarios
python test_chat.py --scenarios
```

### 3. Quick Query Testing

```bash
# Test a specific query
python test_chat.py --query "How many wildlife subjects are tracked?"

# Test with conversation memory
python test_chat.py --thread-id test-1 --query "List subjects"
python test_chat.py --thread-id test-1 --query "How many are elephants?"
```

### 4. Tool Development

```bash
# Check tool schemas
python test_tools.py --schemas

# Test specific tool
python test_tools.py --live
```

## Tips

### Debugging

1. **Agent not responding?**
   - Check OpenAI API key is valid
   - Verify network connectivity
   - Try mock mode to isolate issue

2. **Tools failing?**
   - Verify EARTHRANGER_TOKEN is set
   - Test with `python test_earthranger_api.py`
   - Check domain is correct

3. **Import errors?**
   - Run `pip install -r requirements.txt`
   - Check Python version (3.9+)

### Cost Optimization

```bash
# Use mock mode for development (free)
python test_chat.py --mock

# Use gpt-4o-mini in production (cheaper)
# Set in agent/app.py or via --model flag in CLI
```

### Conversation History

```bash
# Same thread ID = persistent conversation
python test_chat.py --thread-id session-1 --query "Show subjects"
python test_chat.py --thread-id session-1 --query "How many?"

# New thread = fresh start
python test_chat.py --thread-id session-2 --query "Show subjects"
```

## Environment Variables

**For test_chat.py (live mode):**
```env
OPENAI_API_KEY=sk-...
EARTHRANGER_TOKEN=your_token
EARTHRANGER_DOMAIN=sandbox
```

**For test_chat.py --mock:**
```env
# None required!
```

**For test_tools.py --live:**
```env
EARTHRANGER_TOKEN=your_token
EARTHRANGER_DOMAIN=sandbox
```

## Next Steps

After testing:

1. **Move to production CLI:**
   ```bash
   python -m agent.cli --interactive
   ```

2. **Build custom tools:**
   - Edit `agent/tools.py`
   - Add to `EARTHRANGER_TOOLS` list
   - Test with `python test_tools.py`

3. **Add write operations:**
   - Implement in Phase 3
   - Test with HITL approval flow

4. **Deploy as API:**
   - Implement FastAPI wrapper (Phase 4)
   - Use for web/mobile integration
