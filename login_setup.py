import asyncio
from playwright.async_api import async_playwright

async def main():
    print("🌐 Opening persistent browser...")
    print("⏳ You have 3 minutes to manually log into Twitter, LinkedIn, etc.")
    
    # We use pure Playwright to bypass the browser-use wrapper
    async with async_playwright() as p:
        user_data_dir = "C:\\Users\\shiva\\Desktop\\Project Nexus 1\\nexus_chrome_profile"
        
        # Launch the browser using your persistent folder
        context = await p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False # Keep it visible so you can type!
        )
        
        page = await context.new_page()
        await page.goto("https://x.com/login")
        
        # Do absolutely nothing for 180 seconds (3 minutes)
        await asyncio.sleep(180)
        
        print("✅ Time is up! Saving your profile and closing.")
        await context.close()

if __name__ == "__main__":
    asyncio.run(main())