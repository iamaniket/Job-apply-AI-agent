"""
Debug scraper to see actual HTML structure
"""
import time
from selenium.webdriver.common.by import By
from job_apply_ai.scraper.linkedin import LinkedInScraper

class DebugScraper(LinkedInScraper):
    def debug_scrape(self):
        driver = self._configure_driver()
        url = "https://www.linkedin.com/jobs/search?keywords=software%20engineer&location=remote"
        
        try:
            print("Loading page...")
            driver.get(url)
            time.sleep(5)
            
            # Save screenshot
            driver.save_screenshot("linkedin_page.png")
            print("✓ Screenshot saved as linkedin_page.png")
            
            # Get page source
            with open("linkedin_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("✓ HTML saved as linkedin_page.html")
            
            # Try to find job cards
            cards = driver.find_elements(By.CSS_SELECTOR, "[class*='job'], [class*='card'], [data-job-id]")
            print(f"\nFound {len(cards)} potential job elements")
            
            if cards:
                print("\nFirst card classes:")
                print(cards[0].get_attribute("class"))
                print("\nFirst card HTML:")
                print(cards[0].get_attribute("outerHTML")[:500])
                
        finally:
            driver.quit()

scraper = DebugScraper(headless=False)  # Run with visible browser
scraper.debug_scrape()
print("\nCheck the screenshot and HTML file to see what LinkedIn is showing")
