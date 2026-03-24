#!/usr/bin/env python3
"""Generate screenshot images from HTML mockups."""

from playwright.sync_api import sync_playwright
from pathlib import Path

def generate_screenshots():
    """Generate PNG screenshots from HTML mockup files."""
    
    docs_dir = Path(__file__).parent
    output_dir = docs_dir / "images"
    output_dir.mkdir(exist_ok=True)
    
    mockups = [
        ("mockup_dashboard.html", "dashboard.png", "Dashboard - Alerts View"),
        ("mockup_alert_detail.html", "alert-detail.png", "Alert Detail - Campaign View"),
        ("mockup_stats.html", "stats.png", "Statistics & Logs View"),
    ]
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        
        for html_file, output_file, description in mockups:
            html_path = docs_dir / html_file
            output_path = output_dir / output_file
            
            if not html_path.exists():
                print(f"Skipping {html_file} - not found")
                continue
            
            print(f"Generating {output_file}...")
            
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto(f"file://{html_path.absolute()}")
            page.wait_for_load_state("networkidle")
            
            # Take screenshot
            page.screenshot(path=str(output_path), full_page=True)
            print(f"  ✓ Created {output_path}")
            
            page.close()
        
        browser.close()
    
    print("\nAll screenshots generated!")
    print(f"Location: {output_dir}")

if __name__ == "__main__":
    generate_screenshots()
