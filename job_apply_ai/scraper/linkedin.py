"""
LinkedIn Job Scraper Module

This module provides functionality to scrape job listings from LinkedIn,
including job titles, company names, links, and full job descriptions.
"""

import time
import logging
from datetime import datetime, timedelta
import pandas as pd
import undetected_chromedriver as uc
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class LinkedInScraper:
    """
    A class to scrape job listings from LinkedIn.
    """
    
    def __init__(self, headless=True):
        """
        Initialize the LinkedIn scraper.
        
        Args:
            headless (bool): Whether to run the browser in headless mode.
        """
        self.headless = headless
        
    def _configure_driver(self):
        """
        Configure and return a Chrome/Brave WebDriver.
        
        Returns:
            WebDriver: Configured Chrome/Brave WebDriver instance.
        """
        options = webdriver.ChromeOptions()
        
        # Try to detect Brave browser
        import os
        brave_paths = [
            r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
            r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
        ]
        
        brave_path = None
        for path in brave_paths:
            if os.path.exists(path):
                brave_path = path
                logger.info(f"Found Brave browser at: {path}")
                break
        
        if brave_path:
            options.binary_location = brave_path
        
        if self.headless:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        
        # Add user agent to avoid detection
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        driver = uc.Chrome(options=options)
        return driver
    
    def scrape_job_listings(self, keyword, location, max_jobs=10, max_days_old=14):
        """
        Scrape job listings from LinkedIn based on keyword and location.
        
        Args:
            keyword (str): Job title or keyword to search for.
            location (str): Location to search in.
            max_jobs (int): Maximum number of jobs to scrape.
            max_days_old (int): Maximum age of job postings in days.
            
        Returns:
            list: List of dictionaries containing job details.
        """
        logger.info(f"Scraping LinkedIn jobs for '{keyword}' in '{location}'")
        driver = None
        
        try:
            logger.info("Configuring browser...")
            driver = self._configure_driver()
            
            search_url = f"https://www.linkedin.com/jobs/search?keywords={keyword.replace(' ', '%20')}&location={location.replace(' ', '%20')}"
            logger.info(f"Navigating to: {search_url}")
            
            driver.set_page_load_timeout(30)
            driver.get(search_url)
            logger.info("Page loaded successfully")
            
            # Give page time to load
            time.sleep(3)
            
            # Scroll to load more jobs
            logger.info("Scrolling to load jobs...")
            for i in range(3):
                driver.execute_script("window.scrollBy(0, 800);")
                time.sleep(2)
            
            # Wait for job listings to appear
            logger.info("Waiting for job listings...")
            wait = WebDriverWait(driver, 20)
            try:
                wait.until(EC.presence_of_element_located((By.CLASS_NAME, "base-card")))
                logger.info("Job listings found!")
            except TimeoutException:
                logger.warning("Timeout waiting for job listings - trying alternative selectors...")
                # Try alternative selectors
                try:
                    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-job-id]")))
                    logger.info("Found jobs with alternative selector")
                except TimeoutException:
                    logger.error("No job listings found with any selector")
                    if driver:
                        driver.quit()
                    return []
            
            jobs = []
            today = datetime.today()
            
            # Wait a bit more for dynamic content
            time.sleep(2)
            
            # Try to find job cards with different selectors
            job_elements = driver.find_elements(By.CSS_SELECTOR, "div.base-card, li.jobs-search__results-list > li")
            
            if not job_elements:
                logger.warning("No job elements found with standard selectors, trying alternatives...")
                job_elements = driver.find_elements(By.CSS_SELECTOR, "[data-job-id]")
            
            logger.info(f"Found {len(job_elements)} job elements")
            
            for idx, job in enumerate(job_elements[:max_jobs], 1):
                try:
                    # Scroll element into view to trigger lazy loading
                    driver.execute_script("arguments[0].scrollIntoView(true);", job)
                    time.sleep(0.5)
                    
                    # Extract using JavaScript as fallback if regular selectors fail
                    title = ""
                    company = ""
                    link = ""
                    
                    # Try to get the job link first (most reliable)
                    try:
                        link_element = job.find_element(By.CSS_SELECTOR, "a.base-card__full-link, a[href*='/jobs/view/']")
                        link = link_element.get_attribute("href")
                        
                        # Get title using JavaScript
                        title_selectors = [
                            "h3.base-search-card__title",
                            ".base-search-card__title", 
                            "h3",
                            "span.sr-only"
                        ]
                        
                        for selector in title_selectors:
                            try:
                                title_elem = job.find_element(By.CSS_SELECTOR, selector)
                                title = title_elem.text.strip() or driver.execute_script("return arguments[0].innerText || arguments[0].textContent;", title_elem).strip()
                                if title and title != "":
                                    break
                            except:
                                continue
                        
                        # Get company using JavaScript
                        company_selectors = [
                            "h4.base-search-card__subtitle",
                            ".base-search-card__subtitle",
                            "h4",
                            "a.hidden-nested-link"
                        ]
                        
                        for selector in company_selectors:
                            try:
                                company_elem = job.find_element(By.CSS_SELECTOR, selector)
                                company = company_elem.text.strip() or driver.execute_script("return arguments[0].innerText || arguments[0].textContent;", company_elem).strip()
                                if company and company != "":
                                    break
                            except:
                                continue
                        
                        # If we still don't have title/company, extract from link text or use job ID
                        if not title or title == "":
                            title = f"Job posting (ID: {link.split('/')[-1][:20]})"
                        if not company or company == "":
                            company = "Company not specified"
                            
                    except Exception as e:
                        logger.warning(f"Could not extract job {idx}: {str(e)}")
                        continue
                    
                    if not link:
                        continue
                    
                    logger.info(f"Job {idx}: {title[:50]} at {company[:30]}")
                    
                    # Check job posting date
                    try:
                        date_element = job.find_element(By.CSS_SELECTOR, "time")
                        posted_time = date_element.get_attribute("datetime")
                        if posted_time:
                            posted_date = datetime.strptime(posted_time[:10], "%Y-%m-%d")
                            days_ago = (today - posted_date).days
                            if days_ago > max_days_old:
                                logger.info(f"Skipping old job: {title[:30]} (Posted {days_ago} days ago)")
                                continue
                        else:
                            days_ago = "Unknown"
                    except:
                        days_ago = "Unknown"
                    
                    jobs.append({
                        "title": title,
                        "company": company,
                        "link": link,
                        "source": "LinkedIn",
                        "posted_days_ago": days_ago
                    })
                    
                except Exception as e:
                    logger.error(f"Error processing job listing: {str(e)}")
                    continue
            
            logger.info(f"Successfully scraped {len(jobs)} job listings")
            return jobs
            
        except Exception as e:
            logger.error(f"Error during job scraping: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return []
            
        finally:
            if driver:
                logger.info("Closing browser...")
                try:
                    driver.quit()
                except:
                    pass
    
    def fetch_job_description(self, job_url):
        """
        Fetch the full job description from a LinkedIn job URL.
        
        Args:
            job_url (str): URL of the LinkedIn job posting.
            
        Returns:
            tuple: (job_title, company_name, job_description)
        """
        logger.info(f"Fetching job description from {job_url}")
        
        driver = self._configure_driver()
        
        try:
            driver.get(job_url)
            wait = WebDriverWait(driver, 15)
            
            # Job Title
            try:
                title_elem = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h1.topcard__title")))
                job_title = title_elem.text.strip()
            except TimeoutException:
                logger.warning("Could not find job title")
                job_title = ""
            
            # Company Name
            try:
                company_elem = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a.topcard__org-name-link")))
                company_name = company_elem.text.strip()
            except TimeoutException:
                logger.warning("Could not find company name")
                company_name = ""
            
            # Job Description
            try:
                desc_elem = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "description__text")))
                job_description = desc_elem.text.strip()
            except TimeoutException:
                logger.warning("Could not find job description")
                job_description = ""
            
            return job_title, company_name, job_description
            
        except Exception as e:
            logger.error(f"Error fetching job description: {str(e)}")
            return "", "", ""
            
        finally:
            driver.quit()
    
    def save_jobs_to_excel(self, jobs, filename=None):
        """
        Save scraped jobs to an Excel file.
        
        Args:
            jobs (list): List of job dictionaries.
            filename (str, optional): Output filename. If None, generates a filename with today's date.
            
        Returns:
            str: Path to the saved Excel file.
        """
        if not jobs:
            logger.warning("No jobs to save")
            return None
        
        df = pd.DataFrame(jobs)
        
        if filename is None:
            today_date = datetime.today().strftime("%Y-%m-%d")
            filename = f"linkedin_jobs_{today_date}.xlsx"
        
        df.to_excel(filename, index=False)
        logger.info(f"Saved {len(jobs)} jobs to {filename}")
        
        return filename


def main():
    """
    Main function to demonstrate the LinkedIn scraper.
    """
    keyword = input("Enter job title (e.g., Software Engineer): ")
    location = input("Enter location (e.g., Remote, New York, Berlin): ")
    
    scraper = LinkedInScraper(headless=True)
    jobs = scraper.scrape_job_listings(keyword, location)
    
    if jobs:
        # Fetch full job descriptions
        for i, job in enumerate(jobs):
            logger.info(f"Fetching description for job {i+1}/{len(jobs)}: {job['title']}")
            title, company, description = scraper.fetch_job_description(job['link'])
            jobs[i]['description'] = description
        
        # Save to Excel
        filename = scraper.save_jobs_to_excel(jobs)
        print(f"\n✅ Jobs saved to {filename}")
    else:
        print("\n❌ No LinkedIn jobs found.")


if __name__ == "__main__":
    main() 