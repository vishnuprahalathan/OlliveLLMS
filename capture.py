from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch()
        
        # 1. Streamlit Frontend
        print("Capturing Frontend...")
        page = browser.new_page()
        page.goto("http://localhost:8501")
        page.wait_for_timeout(5000) # Wait for UI to render
        page.screenshot(path="screenshot_1_frontend.png", full_page=True)
        
        # 2. FastAPI Backend
        print("Capturing Backend Docs...")
        page.goto("http://localhost:8000/docs")
        page.wait_for_timeout(2000)
        page.screenshot(path="screenshot_2_api_docs.png", full_page=True)
        
        # 3. Grafana Login & Dashboard
        print("Capturing Grafana...")
        page.goto("http://localhost:3000/login")
        page.wait_for_timeout(2000)
        try:
            page.fill("input[name='user']", "admin")
            page.fill("input[name='password']", "admin")
            page.click("button[type='submit']")
            page.wait_for_timeout(3000)
        except Exception:
            pass # Might already be logged in if anonymous auth is on
            
        page.goto("http://localhost:3000/")
        page.wait_for_timeout(3000)
        page.screenshot(path="screenshot_3_grafana.png", full_page=True)
        
        # 4. Prometheus
        print("Capturing Prometheus...")
        page.goto("http://localhost:9090/targets")
        page.wait_for_timeout(2000)
        page.screenshot(path="screenshot_4_prometheus.png", full_page=True)
        
        browser.close()
        print("All screenshots captured successfully!")

if __name__ == "__main__":
    run()
