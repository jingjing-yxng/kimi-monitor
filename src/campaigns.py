"""Campaign generation for PR strategies."""

from typing import Dict
from .models import CampaignStrategy, NewsItem


class CampaignGenerator:
    """Generates marketing strategies for all platforms."""
    
    def __init__(self, news: NewsItem):
        self.news = news
        self.title = news.title
        self.reason = news.importance_reason
        self.score = news.importance_score
        
        # Determine campaign angle based on content
        tl = self.title.lower()
        if "cursor" in tl:
            self.angle = "Kimi vs Cursor - Technical Superiority"
            self.key_msg = "Kimi k1.5 outperforms Cursor in speed, accuracy, and value"
            self.hook = "Cursor who? Here's why serious developers choose Kimi"
        elif "claude" in tl:
            self.angle = "Kimi Technical Parity at Better Value"
            self.key_msg = "Kimi matches Claude's capabilities with superior context"
            self.hook = "Same power, smarter architecture - meet Kimi k1.5"
        elif "copilot" in tl:
            self.angle = "The GitHub Copilot Alternative"
            self.key_msg = "Kimi: More context, better code, no Microsoft lock-in"
            self.hook = "Ditch Copilot. This is what you've been waiting for."
        elif "kimi" in tl:
            self.angle = "Kimi Innovation Leadership"
            self.key_msg = "Kimi continues to push AI coding forward"
            self.hook = "The future of coding is Kimi"
        else:
            self.angle = "AI Industry Thought Leadership"
            self.key_msg = "Kimi's perspective on the evolving AI landscape"
            self.hook = "What this means for the future of coding"
    
    def linkedin(self) -> CampaignStrategy:
        """Generate LinkedIn strategy."""
        example_post = f"""🔥 {self.hook}

{self.title[:80]}...

Here's what this means for developers:

→ AI coding space is heating up
→ Performance matters more than partnerships
→ Context is king (Kimi: 2M tokens)

What's your take? 👇

#AI #Coding #Kimi #DeveloperTools"""
        
        return CampaignStrategy(
            platform="linkedin",
            angle=self.angle,
            key_message=self.key_msg,
            hook=self.hook,
            content={
                "post_types": ["Thought leadership carousel", "Engagement-bait text post"],
                "example_post": example_post,
                "hashtags": ["#AI", "#Coding", "#Kimi", "#DeveloperTools"],
                "best_time": "Tue-Thu, 8-10 AM or 5-6 PM EST",
                "engagement": "Ask controversial question; respond to comments quickly"
            }
        )
    
    def x_twitter(self) -> CampaignStrategy:
        """Generate X/Twitter strategy."""
        return CampaignStrategy(
            platform="x",
            angle=self.angle,
            key_message=self.key_msg,
            hook=self.hook,
            content={
                "format": "Thread" if self.score > 80 else "Single tweet",
                "example_tweet": f"{self.hook}\n\nEveryone's talking about this.\n\nHere's what they're missing 🧵",
                "thread": [
                    f"1/ {self.hook}\n\nThe AI coding wars just got interesting. 👇",
                    f"2/ {self.title[:100]}...\n\nThis signals a shift in how developers work with AI.",
                    "3/ Kimi k1.5 advantages:\n\n✅ 2M context window\n✅ State-of-the-art code gen\n✅ No vendor lock-in",
                    "4/ Bottom line:\n\nTools come and go.\nPerformance endures.\n\nKimi is the upgrade.",
                    "5/ Try Kimi k1.5 today.\n\nDrop 🔥 if you're ready to level up."
                ],
                "hashtags": ["#AI", "#coding", "#buildinpublic"],
                "engagement": "Reply to tech influencers; quote tweet with hot take"
            }
        )
    
    def kol(self) -> CampaignStrategy:
        """Generate KOL/Influencer strategy."""
        return CampaignStrategy(
            platform="kol_influencer",
            angle=self.angle,
            key_message=self.key_msg,
            hook=self.hook,
            content={
                "target_tiers": [
                    {"tier": "Nano (1K-10K)", "qty": 10, "focus": "Authentic tutorials"},
                    {"tier": "Micro (10K-100K)", "qty": 5, "focus": "Comparison content"},
                    {"tier": "Mid (100K-500K)", "qty": 2, "focus": "Sponsored integrations"}
                ],
                "content_concepts": [
                    {"format": "YouTube/TikTok video", "title": "I switched to Kimi for 30 days", "hook": "Results shocked me"},
                    {"format": "Twitter/X thread", "title": "Why Kimi k1.5 is 2024's dev tool", "hook": "Technical deep dive"},
                    {"format": "Live stream", "title": "Building with Kimi - Live", "hook": "Can AI replace pair programming?"}
                ],
                "outreach_dm": f"Hi [Name], big fan of your content. Given the recent {self.title[:40]}... news, wondering if you've tried Kimi k1.5? We'd love your honest take - no script. Interested?",
                "compensation": "Product access + affiliate for nano/micro; flat fee for mid-tier"
            }
        )
    
    def press(self) -> CampaignStrategy:
        """Generate Press/PR strategy."""
        return CampaignStrategy(
            platform="press",
            angle=self.angle,
            key_message=self.key_msg,
            hook=self.hook,
            content={
                "headlines": [
                    f"Kimi Responds to {self.title[:30]}: 'Performance Over Partnerships'",
                    "Kimi k1.5: The Developer-Focused AI Alternative",
                    "Inside Kimi's Strategy to Win the AI Coding Wars"
                ],
                "quotes": [
                    "\"While the industry focuses on partnerships, we focus on performance.\"",
                    "\"Kimi k1.5 was built by developers, for developers. No corporate agendas.\"",
                    "\"Our 2M token context window is a game-changer for real-world coding.\""
                ],
                "target_outlets": [
                    {"outlet": "TechCrunch", "angle": "Market disruption"},
                    {"outlet": "The Verge", "angle": "Developer tools feature"},
                    {"outlet": "VentureBeat", "angle": "AI industry analysis"}
                ],
                "embargo": "24h exclusive to TechCrunch, then wide release",
                "spokesperson": "Head of Product or CTO"
            }
        )
    
    def instagram(self) -> CampaignStrategy:
        """Generate Instagram strategy."""
        return CampaignStrategy(
            platform="instagram",
            angle=self.angle,
            key_message=self.key_msg,
            hook=self.hook,
            content={
                "content_mix": ["Reels 60%", "Carousels 30%", "Stories 10%"],
                "reel_concepts": [
                    {"concept": "POV: Discovered Kimi", "hook": "That moment code writes itself...", "visual": "Screen recording + reaction overlay"},
                    {"concept": "Before vs After Kimi", "hook": "Coding in 2023 vs 2024", "visual": "Split screen comparison"},
                    {"concept": "3 things Kimi does better", "hook": "Number 3 saves hours", "visual": "Fast-paced showcase"}
                ],
                "hashtags": ["#coding", "#programming", "#AI", "#Kimi", "#developer"],
                "aesthetic": "Dark mode, code editor, neon accents, clean typography",
                "posting": "Daily reels, 3-4x carousels/week"
            }
        )
    
    def tiktok(self) -> CampaignStrategy:
        """Generate TikTok strategy."""
        return CampaignStrategy(
            platform="tiktok",
            angle=self.angle,
            key_message=self.key_msg,
            hook=self.hook,
            content={
                "content_series": [
                    {"name": "Kimi in 60 seconds", "freq": "Daily"},
                    {"name": "Coding with Kimi", "freq": "3x/week"}
                ],
                "video_scripts": [
                    {"hook": f"Stop using [competitor]", "content": "Kimi is better because...", "cta": "Link in bio"},
                    {"hook": "This AI wrote my entire app", "content": "Let me show you how", "cta": "Would you trust AI? Comment 👇"}
                ],
                "hashtag_strategy": "1 branded (#KimiAI) + 2 niche (#AIdcoding) + 1-2 broad (#coding)",
                "posting_schedule": "3-5x daily: 11AM, 3PM, 7PM, 10PM",
                "trending_sounds": ["Tech/tutorial sounds", "Transformation sounds"]
            }
        )
    
    def generate_all(self) -> Dict[str, CampaignStrategy]:
        """Generate campaigns for all platforms."""
        return {
            "linkedin": self.linkedin(),
            "x": self.x_twitter(),
            "kol": self.kol(),
            "press": self.press(),
            "instagram": self.instagram(),
            "tiktok": self.tiktok()
        }
