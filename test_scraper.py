"""
Quick test script for LinkedIn scraper
"""
import sys
import logging
from job_apply_ai.scraper.linkedin import LinkedInScraper

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

print("Testing LinkedIn Scraper...")
print("-" * 50)

try:
    scraper = LinkedInScraper(headless=True)
    print("✓ Scraper initialized")
    
    print("\nAttempting to scrape 3 jobs...")
    jobs = scraper.scrape_job_listings("software engineer", "remote", max_jobs=3)
    
    print(f"\n✓ Scraping completed!")
    print(f"Found {len(jobs)} jobs")
    
    if jobs:
        print("\nFirst job:")
        print(f"  Title: {jobs[0].get('title', 'N/A')}")
        print(f"  Company: {jobs[0].get('company', 'N/A')}")
        print(f"  Link: {jobs[0].get('link', 'N/A')[:50]}...")
    else:
        print("\n⚠ No jobs found - this might indicate LinkedIn is blocking automated access")
        print("   You may need to log in to LinkedIn or adjust the scraper")
        
except Exception as e:
    print(f"\n✗ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "-" * 50)
print("Test completed!")
