"""
Autonomous Research Agent
------------------------
An AI agent that can search the internet, collect data, and generate comprehensive reports.
"""

import os
import json
from typing import List, Dict, Any
from datetime import datetime
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.tools import Tool
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage, HumanMessage
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
import asyncio


class ResearchTools:
    """Collection of tools for the research agent"""
    
    def __init__(self, openai_api_key: str, serper_api_key: str = None):
        self.openai_api_key = openai_api_key
        self.serper_api_key = serper_api_key
        self.llm = ChatOpenAI(
            temperature=0.7,
            model="gpt-4o-mini",
            api_key=openai_api_key
        )
    
    def search_internet(self, query: str) -> str:
        """
        Search the internet using Serper API or DuckDuckGo as fallback
        """
        print(f"🔍 Searching: {query}")
        
        # Try Serper API first if available
        if self.serper_api_key:
            try:
                url = "https://google.serper.dev/search"
                payload = json.dumps({"q": query, "num": 10})
                headers = {
                    'X-API-KEY': self.serper_api_key,
                    'Content-Type': 'application/json'
                }
                response = requests.post(url, headers=headers, data=payload, timeout=10)
                results = response.json()
                
                # Format results
                search_results = []
                if 'organic' in results:
                    for item in results['organic'][:5]:
                        search_results.append({
                            'title': item.get('title', ''),
                            'link': item.get('link', ''),
                            'snippet': item.get('snippet', '')
                        })
                return json.dumps(search_results, indent=2)
            except Exception as e:
                print(f"⚠️ Serper API failed: {e}, falling back to DuckDuckGo")
        
        # Fallback to DuckDuckGo HTML scraping
        try:
            search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(search_url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            results = []
            for result in soup.find_all('div', class_='result')[:5]:
                title_elem = result.find('a', class_='result__a')
                snippet_elem = result.find('a', class_='result__snippet')
                
                if title_elem:
                    results.append({
                        'title': title_elem.get_text(strip=True),
                        'link': title_elem.get('href', ''),
                        'snippet': snippet_elem.get_text(strip=True) if snippet_elem else ''
                    })
            
            return json.dumps(results, indent=2) if results else "No results found"
        
        except Exception as e:
            return f"Search failed: {str(e)}"
    
    def scrape_webpage(self, url: str) -> str:
        """
        Scrape content from a webpage
        """
        print(f"📄 Scraping: {url}")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text
            text = soup.get_text(separator='\n', strip=True)
            
            # Clean up text
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            text = '\n'.join(lines)
            
            # Limit text length
            max_length = 5000
            if len(text) > max_length:
                text = text[:max_length] + "...[truncated]"
            
            return text
        
        except Exception as e:
            return f"Failed to scrape {url}: {str(e)}"
    
    def summarize_content(self, content: str, focus: str = "") -> str:
        """
        Summarize content using GPT
        """
        print(f"📝 Summarizing content...")
        
        try:
            prompt = f"""Summarize the following content in a clear and concise manner.
            
Focus area: {focus if focus else 'General summary'}

Content:
{content[:10000]}  # Limit token usage

Provide a structured summary with key points."""

            response = self.llm.invoke([HumanMessage(content=prompt)])
            return response.content
        
        except Exception as e:
            return f"Summarization failed: {str(e)}"
    
    def generate_report(self, research_data: str, topic: str) -> str:
        """
        Generate a comprehensive research report
        """
        print(f"📊 Generating report on: {topic}")
        
        try:
            prompt = f"""You are a professional research analyst. Generate a comprehensive research report on the following topic:

Topic: {topic}

Research Data:
{research_data}

Please create a well-structured report with:
1. Executive Summary
2. Key Findings (bullet points)
3. Detailed Analysis
4. Sources/References
5. Conclusion

Make it professional, clear, and actionable."""

            response = self.llm.invoke([HumanMessage(content=prompt)])
            return response.content
        
        except Exception as e:
            return f"Report generation failed: {str(e)}"


class AutonomousResearchAgent:
    """Main Research Agent using LangChain"""
    
    def __init__(self, openai_api_key: str, serper_api_key: str = None):
        self.openai_api_key = openai_api_key
        self.research_tools = ResearchTools(openai_api_key, serper_api_key)
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            temperature=0.7,
            model="gpt-4o-mini",
            api_key=openai_api_key
        )
        
        # Create tools
        self.tools = self._create_tools()
        
        # Create agent
        self.agent = self._create_agent()
    
    def _create_tools(self) -> List[Tool]:
        """Create LangChain tools"""
        return [
            Tool(
                name="search_internet",
                func=self.research_tools.search_internet,
                description="Search the internet for information. Input should be a search query string."
            ),
            Tool(
                name="scrape_webpage",
                func=self.research_tools.scrape_webpage,
                description="Scrape and extract text content from a webpage. Input should be a valid URL."
            ),
            Tool(
                name="summarize_content",
                func=self.research_tools.summarize_content,
                description="Summarize text content. Input should be the text to summarize."
            ),
            Tool(
                name="generate_report",
                func=lambda data: self.research_tools.generate_report(data, "Research Topic"),
                description="Generate a comprehensive research report. Input should be the research data collected."
            )
        ]
    
    def _create_agent(self) -> AgentExecutor:
        """Create the LangChain agent"""
        
        # Create prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an autonomous research agent. Your goal is to conduct thorough research and generate comprehensive reports.

Your workflow should be:
1. **Search**: Use search_internet to find relevant information
2. **Collect**: Use scrape_webpage to gather detailed data from promising sources
3. **Analyze**: Use summarize_content to extract key insights
4. **Report**: Use generate_report to create a final comprehensive report

Be thorough, verify information from multiple sources, and provide well-structured outputs."""),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Create agent
        agent = create_openai_tools_agent(self.llm, self.tools, prompt)
        
        # Create agent executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=10,
            handle_parsing_errors=True
        )
        
        return agent_executor
    
    def research(self, query: str) -> Dict[str, Any]:
        """
        Conduct research on a given query
        """
        print(f"\n🚀 Starting research on: {query}\n")
        print("=" * 80)
        
        start_time = datetime.now()
        
        try:
            # Run the agent
            result = self.agent.invoke({"input": query})
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            return {
                "success": True,
                "query": query,
                "result": result.get("output", "No output generated"),
                "duration_seconds": duration,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            return {
                "success": False,
                "query": query,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }


# Simple usage example
if __name__ == "__main__":
    # Load API keys from environment
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    SERPER_API_KEY = os.getenv("SERPER_API_KEY")  # Optional
    
    if not OPENAI_API_KEY:
        print("❌ Error: OPENAI_API_KEY not found in environment variables")
        print("Please set it using: export OPENAI_API_KEY='your-key-here'")
        exit(1)
    
    # Create agent
    agent = AutonomousResearchAgent(OPENAI_API_KEY, SERPER_API_KEY)
    
    # Example research query
    query = "Find top AI startups in healthcare and summarize them"
    
    # Conduct research
    result = agent.research(query)
    
    # Display results
    print("\n" + "=" * 80)
    print("📊 RESEARCH RESULTS")
    print("=" * 80)
    print(f"\nQuery: {result['query']}")
    print(f"Success: {result['success']}")
    
    if result['success']:
        print(f"\nResult:\n{result['result']}")
        print(f"\nCompleted in: {result['duration_seconds']:.2f} seconds")
    else:
        print(f"\nError: {result['error']}")
