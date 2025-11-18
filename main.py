import pandas as pd
from playwright.async_api import async_playwright
import asyncio # You'll need this to run the async function

async def scrape_booking(): # Define the scraping logic inside an async function
    # Note the 'async' context manager is already correctly applied below:
    async with async_playwright() as p:

        page_url = "https://www.booking.com/searchresults.en-gb.html?label=gog235jc-10CAIoQ0ICZWdIM1gDaEOIAQGYATO4ARnIAQzYAQPoAQH4AQGIAgGoAgG4ApiC7sgGwAIB0gIkYTI0ZmI4NzYtYzg2OS00MjI0LWJhMWYtYjRmMGYyNTQyMDNl2AIB4AIB&sid=2c4529bcf2c218f4d5e0b3423d6d5216&aid=356980&city=-290692"
        
        # 1. MUST BE AWAITED
        browser = await p.chromium.launch(headless=False)
        
        # 2. MUST BE AWAITED
        page = await browser.new_page()
        
        # 3. MUST BE AWAITED
        await page.goto(page_url, timeout=60000)
        
        # 4. Must use .all() or .all_text_contents() which are async
        hotels = await page.locator('//div[@data-testid="property-card"]').all()

        hotels_list = []
        for hotel in hotels:
            hotel_dict = {}
            
            # 5. ALL Playwright methods interacting with the page must be AWAITED
            hotel_dict['hotel'] = await hotel.locator('//div[@data-testid="title"]').inner_text()
            hotel_dict['price'] = await hotel.locator('//span[@data-testid="price-and-discounted-price"]').inner_text()
            hotel_dict['score'] = await hotel.locator('//div[@data-testid="review-score"]/div[1]').inner_text()
            hotel_dict['avg review'] = await hotel.locator('//div[@data-testid="review-score"]/div[2]/div[1]').inner_text()
            
            reviews_text = await hotel.locator('//div[@data-testid="review-score"]/div[2]/div[2]').inner_text()
            hotel_dict['reviews count'] = reviews_text.split()[0]
            
            hotels_list.append(hotel_dict)

        df = pd.DataFrame(hotels_list)
        df.to_csv('hotels_list.xlsx', index=False)
        
        # 6. MUST BE AWAITED
        await browser.close()
        
# Execute the async function
# If you are in a Jupyter/IPython environment, you can run:
# await scrape_booking()

# If you are in a regular Python script, use:
# if __name__ == "__main__":
#     asyncio.run(scrape_booking())