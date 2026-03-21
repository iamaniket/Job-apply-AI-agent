# Migration Guide: OpenAI to Claude (Anthropic)

This guide explains how to switch from OpenAI to Claude (Anthropic) API in the Job Application AI Agent.

## What Changed

- **Old**: Used OpenAI's GPT-4 model
- **New**: Uses Anthropic's Claude Sonnet 4 model

## Benefits of Claude

- More affordable pricing
- Better instruction following
- Larger context window
- More recent knowledge cutoff
- Better at structured outputs

## Setup Steps

### 1. Get Your Anthropic API Key

1. Visit [https://console.anthropic.com/](https://console.anthropic.com/)
2. Create an account or log in
3. Go to API Keys section
4. Generate a new API key
5. Copy the key (it starts with `sk-ant-`)

### 2. Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` and add your API key:

```
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key-here
SECRET_KEY=some-random-secret-key
```

### 3. Install Dependencies

Run the installation script to install the new dependencies:

**Windows:**
```bash
.\install.bat
```

**Linux/Mac:**
```bash
./install.sh
```

Or manually install:
```bash
pip install anthropic>=0.40.0
```

### 4. Update Your Code (If Using Programmatically)

If you're importing the integration directly in your code, update the imports:

**Old:**
```python
from src.utils.openai_integration import OpenAIIntegration

ai = OpenAIIntegration(api_key="your-key")
```

**New:**
```python
from src.utils.claude_integration import ClaudeIntegration

ai = ClaudeIntegration(api_key="your-key")
```

### 5. Test the Integration

Run the test script to verify everything works:

```bash
python "Automatic CV and Cover Letter with API/test_claude_integration.py"
```

## API Differences

### Initialization

**OpenAI:**
```python
from openai import OpenAI
client = OpenAI(api_key="...")
```

**Claude:**
```python
from anthropic import Anthropic
client = Anthropic(api_key="...")
```

### API Calls

**OpenAI:**
```python
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": prompt}]
)
result = response.choices[0].message.content
```

**Claude:**
```python
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=2000,
    messages=[{"role": "user", "content": prompt}]
)
result = response.content[0].text
```

### Environment Variables

- **OpenAI**: `OPENAI_API_KEY`
- **Claude**: `ANTHROPIC_API_KEY`

## Pricing Comparison (as of March 2026)

### OpenAI GPT-4
- Input: $30 per 1M tokens
- Output: $60 per 1M tokens

### Claude Sonnet 4
- Input: $3 per 1M tokens  
- Output: $15 per 1M tokens

**Claude is approximately 10x cheaper!**

## Important Notes

1. **Backward Compatibility**: The old `openai_integration.py` file is still in the project if you need to revert
2. **Same Interface**: Both integrations have the same method signatures, so switching is seamless
3. **Performance**: Claude Sonnet 4 is the latest model and performs excellently for CV/cover letter tailoring

## Troubleshooting

### "Anthropic API key is not set"
- Ensure you've set `ANTHROPIC_API_KEY` in your `.env` file
- Or pass it directly: `ClaudeIntegration(api_key="your-key")`

### Import errors
- Make sure you've installed the anthropic package: `pip install anthropic`
- Check that you're using the updated requirements.txt

### Rate limits
- Claude has rate limits based on your tier
- Default is 50 requests per minute
- If you hit limits, add delays between requests

## Support

For Anthropic API documentation, visit:
- [Anthropic API Docs](https://docs.anthropic.com/)
- [Claude models overview](https://docs.anthropic.com/en/docs/about-claude/models)

## Reverting to OpenAI

If you need to revert to OpenAI:

1. Change `requirements.txt`: `anthropic>=0.40.0` → `openai>=1.0.0`
2. In `document_updater.py`, change imports back to `openai_integration`
3. Set `OPENAI_API_KEY` instead of `ANTHROPIC_API_KEY`
4. Reinstall dependencies: `pip install -r requirements.txt`
