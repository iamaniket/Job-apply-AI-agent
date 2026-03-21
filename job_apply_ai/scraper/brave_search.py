"""
Brave Search API integration for job search.
More reliable than web scraping and doesn't require browser automation.
"""

import os
import logging
import requests
from typing import List, Dict, Optional
import time

logger = logging.getLogger(__name__)


class BraveJobSearcher:
    """Search for jobs using Brave Search API."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Brave Search API client.
        
        Args:
            api_key: Brave Search API key (optional, can use env variable)
        """
        self.api_key = api_key or os.environ.get("BRAVE_API_KEY")
        self.base_url = "https://api.search.brave.com/res/v1/web/search"
        
    def is_api_key_set(self) -> bool:
        """Check if API key is configured."""
        return bool(self.api_key)
    
    def search_jobs(self, keyword: str, location: str = "", max_jobs: int = 10) -> List[Dict]:
        """
        Search for jobs using Brave Search API.
        
        Args:
            keyword: Job title or keyword to search for
            location: Location to search in (optional)
            max_jobs: Maximum number of jobs to return
            
        Returns:
            List of job dictionaries with title, company, link, description
        """
        if not self.is_api_key_set():
            raise ValueError("Brave API key is not set. Set BRAVE_API_KEY environment variable.")
        
        # Build search query - target individual job postings
        if location:
            query = f'"{keyword}" jobs {location} (site:linkedin.com/jobs/view OR site:indeed.com/viewjob OR site:glassdoor.com/job-listing)'
        else:
            query = f'"{keyword}" jobs (site:linkedin.com/jobs/view OR site:indeed.com/viewjob OR site:glassdoor.com/job-listing)'
        
        logger.info(f"Searching Brave for: {query}")
        
        headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.api_key
        }
        
        params = {
            "q": query,
            "count": min(max_jobs * 2, 20),  # Get extra results to filter
            "search_lang": "en",
            "country": "US",
            "safesearch": "off"
        }
        
        try:
            response = requests.get(self.base_url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            jobs = []
            web_results = data.get("web", {}).get("results", [])
            
            logger.info(f"Brave returned {len(web_results)} search results")
            
            for result in web_results[:max_jobs]:
                # Extract job information
                title = result.get("title", "").strip()
                url = result.get("url", "").strip()
                description = result.get("description", "").strip()
                
                # Try to extract company name from title or description
                company = self._extract_company(title, description)
                
                # Filter out non-job pages
                if not self._is_job_posting(url, title):
                    continue
                
                job = {
                    "title": self._clean_title(title),
                    "company": company,
                    "link": url,
                    "description": description,
                    "source": self._get_source(url),
                    "posted_days_ago": "Unknown"
                }
                
                jobs.append(job)
                logger.info(f"Found job: {job['title']} at {job['company']}")
                
                if len(jobs) >= max_jobs:
                    break
            
            logger.info(f"Successfully found {len(jobs)} jobs")
            return jobs
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error calling Brave Search API: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error processing search results: {str(e)}")
            raise
    
    def fetch_job_description(self, job_url: str) -> tuple:
        """
        Fetch full job description from URL.
        Note: This makes a simple HTTP request. For better results,
        consider using the browser-based scraper for authenticated pages.
        
        Args:
            job_url: URL of the job posting
            
        Returns:
            tuple: (job_title, company_name, job_description)
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(job_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Basic extraction - could be improved with BeautifulSoup
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return ("Job Title", "Company", text[:2000])  # Return first 2000 chars
            
        except Exception as e:
            logger.warning(f"Could not fetch description from {job_url}: {str(e)}")
            return ("", "", "Could not fetch job description")
    
    def _extract_company(self, title: str, description: str) -> str:
        """Extract company name from title or description."""
        # Common patterns: "Title at Company" or "Title - Company"
        if " at " in title:
            parts = title.split(" at ")
            if len(parts) >= 2:
                return parts[1].split(" - ")[0].split(" | ")[0].strip()
        
        if " - " in title:
            parts = title.split(" - ")
            if len(parts) >= 2:
                return parts[1].split(" | ")[0].strip()
        
        # Look for company in description
        if "Company:" in description:
            return description.split("Company:")[1].split(".")[0].strip()
        
        return "Company not specified"
    
    def _clean_title(self, title: str) -> str:
        """Clean up job title by removing company names and extra info."""
        # Remove common suffixes
        separators = [" at ", " - ", " | ", " – "]
        for sep in separators:
            if sep in title:
                title = title.split(sep)[0]
                break
        
        return title.strip()
    
    def _is_job_posting(self, url: str, title: str) -> bool:
        """Check if URL and title look like a job posting."""
        # Exclude aggregator/search pages
        exclude_patterns = [
            "/jobs?", "/jobs/search", "q-", "-jobs.html",
            "/search?", "/browse", "/find-jobs",
            "job-openings", "career-opportunities"
        ]
        
        url_lower = url.lower()
        
        # Exclude job listing pages
        for pattern in exclude_patterns:
            if pattern in url_lower:
                return False
        
        # Include only individual job pages
        include_patterns = [
            "/jobs/view/", "/viewjob", "/job-listing/",
            "/job/", "/position/", "/careers/jobs/"
        ]
        
        for pattern in include_patterns:
            if pattern in url_lower:
                return True
        
        return False
    
    def _get_source(self, url: str) -> str:
        """Determine the source platform from URL."""
        url_lower = url.lower()
        if "linkedin.com" in url_lower:
            return "LinkedIn"
        elif "indeed.com" in url_lower:
            return "Indeed"
        elif "glassdoor.com" in url_lower:
            return "Glassdoor"
        else:
            return "Other"
