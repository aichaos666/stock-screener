import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import WebDriverException

options = Options()

# --- Stealth Configs to Minimize Bot Detection Flags ---
options.add_argument('--disable-blink-features=AutomationControlled')
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option('useAutomationExtension', False)
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

selenium_url = os.getenv("SELENIUM_URL", "http://selenium-chrome:4444/wd/hub")
print(f"Establishing connection to Docker Selenium node {selenium_url} ...")
driver = webdriver.Remote(
    command_executor=selenium_url,
    options=options
)

# Overwrites the window.navigator.webdriver profile to hide the automation flag
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

# timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

reddit_home = os.getenv("REDDIT_DATA_HOME", "/app/data/.cache/reddit")
hot_limit = os.getenv("HOT_LIMIT", "100")

def download_subreddit(subreddit):
    # Download wsb hot file
    print(f"Downloading {subreddit}/hot.json?limit={hot_limit}")
    driver.get(f"https://www.reddit.com/r/{subreddit}/hot.json?limit={hot_limit}")
    time.sleep(5)
    # Extract only the visible text content from the webpage
    body_text = driver.find_element(By.TAG_NAME, "body").text
    # print("\n=== CURRENT PAGE TEXT ===")
    # print(body_text[:1000]) # Prints the first 2000 characters to keep logs readable
    # print("=========================\n")

    # Write to json file
    HOT_FILE_PATH = f"{reddit_home}/{subreddit}.json"
    with open(HOT_FILE_PATH, "w", encoding="utf-8") as f:
        f.write(body_text)
    print(f"Successfully saved {subreddit}/hot.json to {HOT_FILE_PATH}", ":", len(body_text))

    # HOT_W_TIMESTAMP = f"{reddit_home}/{subreddit}_{timestamp}.json"
    # with open(HOT_W_TIMESTAMP, "w", encoding="utf-8") as f:
    #     f.write(body_text)
    # print(f"Successfully saved {subreddit}/hot.json to {HOT_W_TIMESTAMP}")

try:
    print("Navigating to Reddit login page...")
    driver.get("https://www.reddit.com/")
    time.sleep(5)

    # reload to bypass security check
    driver.get("https://www.reddit.com/")
    print(f"Current destination page title: {driver.title}")

    with open(f"{reddit_home}/.subreddits", "r", encoding="utf-8") as file:
        for line in file:
            clean_line = line.strip()
            if clean_line:
                download_subreddit(line.strip())

    # download_subreddit("wallstreetbets")
    # download_subreddit("options")
    # download_subreddit("optionstrading")
    # download_subreddit("stocks")

finally:
    print("Shutting down automation process instance clean...")
    driver.quit()
