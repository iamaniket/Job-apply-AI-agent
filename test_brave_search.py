"""
Test Brave Search API for job searching
"""
import os
from dotenv import load_dotenv
from job_apply_ai.scraper.brave_search import BraveJobSearcher

# Load environment variables from .env file
load_dotenv()

print("Testing Brave Search API...")
print("-" * 50)

searcher = BraveJobSearcher()

if not searcher.is_api_key_set():
    print("⚠ BRAVE_API_KEY not set!")
    print("Please add your Brave Search API key to the .env file:")
    print("BRAVE_API_KEY=your-api-key-here")
    print("\nGet your API key from: https://brave.com/search/api/")
    exit(1)

print("✓ Brave API key is set")
print("\nSearching for 'software engineer' jobs...")

try:
    jobs = searcher.search_jobs("software engineer", "remote", max_jobs=5)
    
    print(f"\n✓ Found {len(jobs)} jobs!")
    print("-" * 50)
    
    for i, job in enumerate(jobs, 1):
        print(f"\nJob {i}:")
        print(f"  Title: {job['title']}")
        print(f"  Company: {job['company']}")
        print(f"  Source: {job['source']}")
        print(f"  Link: {job['link'][:60]}...")
        print(f"  Description: {job['description'][:100]}...")
    
    print("\n" + "-" * 50)
    print("✓ Brave Search API is working perfectly!")
    
except Exception as e:
    print(f"\n✗ Error: {str(e)}")
    import traceback
    traceback.print_exc()
