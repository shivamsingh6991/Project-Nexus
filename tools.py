from langchain_core.tools import tool
from playwright.sync_api import sync_playwright 
import time



@tool
def visual_web_search(query: str) -> str:
    """ Use this tool to open a real web browser and search for information.
    Input should be the exact search query.
    """ 
    print(f"\n [Nexus Hands] Opening the real browser to search for '{query}' ")
## here we are building the context manager where we are using with for wraping the execution of the code into the context manager"""
    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False , slow_mo=500)
        page = browser.new_page()

        page.goto("https://duckduckgo.com")
        page.fill('input[name="q"]', query)
        page.press('input[name="q"]',"Enter")

        page.wait_for_timeout(3000)

        print("Nexus is extracting the dat from the page..")
        results = page.locator("body").inner_text()

        browser.close()
        return results[:1000]


        
