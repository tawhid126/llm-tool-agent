# 🤖 Autonomous Research Agent

An AI-powered research agent that autonomously searches the internet, collects data, and generates comprehensive reports using LangChain, OpenAI, and FastAPI.

## 🌟 Features

- **🔍 Internet Search**: Automatically searches the web for relevant information
- **📄 Web Scraping**: Extracts and collects data from multiple sources
- **📝 Content Summarization**: Summarizes large amounts of text into key insights
- **📊 Report Generation**: Creates comprehensive, structured research reports
- **🚀 FastAPI Server**: RESTful API for easy integration
- **🔧 Tool-Based Architecture**: Uses LangChain's agent framework with custom tools

## 🏗️ Architecture

```
User Query → Search → Scrape → Summarize → Report
              ↓         ↓         ↓          ↓
           Internet   Webpages   GPT-4    Final
           Search     Content   Analysis  Report
```

## 📋 Tech Stack

- **Python 3.8+**
- **LangChain**: Agent framework and orchestration
- **OpenAI GPT-4**: Language model for analysis and generation
- **FastAPI**: Web framework for API
- **BeautifulSoup4**: Web scraping
- **Requests**: HTTP client
- **Uvicorn**: ASGI server

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd Agentic_ai

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Keys

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use any text editor
```

Add your OpenAI API key:
```env
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
```

**Optional**: Add Serper API key for better search results:
```env
SERPER_API_KEY=your-serper-api-key-here
```

> **Get API Keys:**
> - OpenAI: https://platform.openai.com/api-keys
> - Serper (Optional): https://serper.dev/

### 4. Run the Agent

#### CLI Mode (Direct)

```bash
python agent.py
```

#### API Server Mode

```bash
python main.py
```

The server will start at `http://localhost:8000`

Access interactive API docs at: `http://localhost:8000/docs`

## 💻 Usage Examples

### Using the CLI

```python
from agent import AutonomousResearchAgent
import os

# Initialize agent
agent = AutonomousResearchAgent(
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    serper_api_key=os.getenv("SERPER_API_KEY")  # Optional
)

# Conduct research
result = agent.research("Find top AI startups in healthcare and summarize them")

print(result['result'])
```

### Using the API

#### Test with curl

```bash
curl -X POST "http://localhost:8000/research" \
  -H "Content-Type: application/json" \
  -d '{"query": "Find top AI startups in healthcare and summarize them"}'
```

#### Test with Python requests

```python
import requests

response = requests.post(
    "http://localhost:8000/research",
    json={"query": "Find top AI startups in healthcare and summarize them"}
)

result = response.json()
print(result['result'])
```

#### Test with JavaScript/Fetch

```javascript
fetch('http://localhost:8000/research', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: 'Find top AI startups in healthcare and summarize them'
  })
})
.then(response => response.json())
.then(data => console.log(data.result));
```

## 📚 API Endpoints

### `GET /`
Root endpoint with API information

### `GET /health`
Health check endpoint
```json
{
  "status": "healthy",
  "message": "Agent is ready",
  "api_keys_configured": {
    "openai": true,
    "serper": false
  }
}
```

### `POST /research`
Conduct research on a query

**Request:**
```json
{
  "query": "Find top AI startups in healthcare and summarize them"
}
```

**Response:**
```json
{
  "success": true,
  "query": "Find top AI startups in healthcare and summarize them",
  "result": "# Research Report\n\n## Executive Summary\n...",
  "duration_seconds": 45.23,
  "timestamp": "2026-03-07T10:30:00"
}
```

### `GET /examples`
Get example queries

## 🛠️ Available Tools

The agent has access to these tools:

1. **search_internet**: Search the web for information
2. **scrape_webpage**: Extract content from URLs
3. **summarize_content**: Summarize text using GPT-4
4. **generate_report**: Create comprehensive research reports

## 🔧 Configuration

Edit `config.py` or `.env` to customize:

```env
# Model Configuration
MODEL_NAME=gpt-4o-mini          # or gpt-4, gpt-4-turbo
TEMPERATURE=0.7                  # 0.0 to 1.0

# Agent Configuration
MAX_ITERATIONS=10                # Maximum tool uses
TIMEOUT_SECONDS=300              # 5 minutes timeout

# Server Configuration
HOST=0.0.0.0
PORT=8000
```

## 📝 Example Queries

- "Find top AI startups in healthcare and summarize them"
- "What are the latest trends in renewable energy?"
- "Research the impact of quantum computing on cybersecurity"
- "Find and summarize recent breakthroughs in gene therapy"
- "Analyze the top 5 SaaS companies and their business models"
- "What are the emerging technologies in fintech?"
- "Research best practices for microservices architecture"

## 🔍 How It Works

1. **User submits a query** via CLI or API
2. **Agent analyzes the request** and creates a research plan
3. **Search Tool** finds relevant web sources
4. **Scraper Tool** extracts detailed content from promising URLs
5. **Summarizer Tool** condenses information into key insights
6. **Report Generator** creates a structured, comprehensive report
7. **Results are returned** to the user

## 🚨 Troubleshooting

### "OPENAI_API_KEY not found"
Make sure you've created a `.env` file and added your OpenAI API key.

### "Agent not initialized"
Check that your API key is valid and you have credits in your OpenAI account.

### "Search failed"
The agent uses DuckDuckGo as a fallback. For better results, add a Serper API key.

### Rate Limits
If you hit rate limits, reduce `MAX_ITERATIONS` or add delays between requests.

## 📈 Performance Tips

- **Use Serper API** for faster and more reliable search results
- **Adjust temperature** (lower = more focused, higher = more creative)
- **Limit iterations** to control costs and time
- **Cache results** for repeated queries

## 🔒 Security Notes

- Never commit `.env` file to version control
- Keep API keys secure and rotate them regularly
- Use environment variables in production
- Implement rate limiting for public APIs

## 🤝 Contributing

Feel free to extend the agent with:
- Additional tools (database queries, API calls, etc.)
- Custom report formats (PDF, HTML, etc.)
- Specialized search capabilities
- Multi-language support

## 📄 License

MIT License - Feel free to use and modify!

## 🎯 Future Enhancements

- [ ] PDF report generation
- [ ] Image and video content extraction
- [ ] Multi-source fact verification
- [ ] Scheduled research jobs
- [ ] Research history and caching
- [ ] Custom data source integration
- [ ] Voice query support
- [ ] Real-time streaming results

## 📞 Support

For issues or questions:
- Check the [API documentation](http://localhost:8000/docs)
- Review error messages in terminal output
- Ensure all dependencies are installed correctly

---

**Built with ❤️ using LangChain, OpenAI, and FastAPI**
