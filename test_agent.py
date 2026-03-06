"""
Test script for the Autonomous Research Agent
Run this to test the agent functionality
"""

import os
from dotenv import load_dotenv
from agent import AutonomousResearchAgent

# Load environment variables
load_dotenv()


def test_agent():
    """Test the research agent with example queries"""
    
    print("🧪 Testing Autonomous Research Agent\n")
    print("=" * 80)
    
    # Check for API key
    openai_key = os.getenv("OPENAI_API_KEY")
    serper_key = os.getenv("SERPER_API_KEY")
    
    if not openai_key:
        print("❌ Error: OPENAI_API_KEY not found!")
        print("Please create a .env file and add your OpenAI API key.")
        print("Example: OPENAI_API_KEY=sk-your-key-here")
        return
    
    print("✅ API keys loaded")
    print(f"   - OpenAI: {'✓' if openai_key else '✗'}")
    print(f"   - Serper: {'✓' if serper_key else '✗ (optional)'}")
    print()
    
    # Initialize agent
    print("🤖 Initializing agent...")
    agent = AutonomousResearchAgent(openai_key, serper_key)
    print("✅ Agent ready!\n")
    
    # Test queries
    test_queries = [
        "Find top AI startups in healthcare and summarize them",
        # Uncomment to test more queries:
        # "What are the latest trends in renewable energy?",
        # "Research the impact of quantum computing on cybersecurity",
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'=' * 80}")
        print(f"📋 Test {i}/{len(test_queries)}")
        print(f"Query: {query}")
        print('=' * 80)
        
        # Run research
        result = agent.research(query)
        
        # Display results
        print("\n📊 RESULTS:")
        print(f"Success: {result['success']}")
        print(f"Duration: {result.get('duration_seconds', 0):.2f} seconds")
        
        if result['success']:
            print(f"\n{result['result']}")
        else:
            print(f"\n❌ Error: {result.get('error', 'Unknown error')}")
        
        print(f"\n{'=' * 80}")
    
    print("\n✅ Testing complete!")


if __name__ == "__main__":
    test_agent()
