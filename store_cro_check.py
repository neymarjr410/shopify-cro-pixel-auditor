#!/usr/bin/env python3
"""Zero-dependency Shopify / WooCommerce CRO, Pixel & Retention Auditor CLI.
Bulk Cloud & MCP API version: https://apify.com/sitepulsedigital/ecommerce-store-conversion-cro-auditor
"""
import json, sys, urllib.request

CHECKS = {
    "Meta Pixel": ("connect.facebook.net", "fbq("),
    "GA4 / Google Ads": ("googletagmanager.com/gtag", "gtag("),
    "TikTok Pixel": ("analytics.tiktok.com", "ttq.load"),
    "Klaviyo": ("static.klaviyo.com", "_learnq"),
    "Reviews (Yotpo/Judge.me/Okendo/Loox)": ("yotpo.com", "judge.me", "okendo", "loox.io"),
    "BNPL / Shop Pay": ("shop_pay", "klarna.com", "afterpay.com"),
}

def audit_store(domain: str) -> dict:
    dom = domain.strip().lower().replace("https://", "").replace("http://", "").split("/")[0]
    req = urllib.request.Request(f"https://{dom}", headers={"User-Agent": "ShopifyCROCLI/1.0"})
    with urllib.request.urlopen(req, timeout=12) as r:
        html = r.read(300000).decode("utf-8", errors="ignore").lower()
    platform = "Shopify" if ("cdn.shopify.com" in html or "myshopify.com" in html) else ("WooCommerce" if "woocommerce" in html else "Custom")
    found = [k for k, sigs in CHECKS.items() if any(s in html for s in sigs)]
    missing = [k for k in CHECKS if k not in found]
    return {"store": dom, "platform": platform, "detected": found, "missing_revenue_levers": missing, "bulk_api": "https://apify.com/sitepulsedigital"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python store_cro_check.py allbirds.com")
        sys.exit(1)
    print(json.dumps([audit_store(d) for d in sys.argv[1:]], indent=2))
