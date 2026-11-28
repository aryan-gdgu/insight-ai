"""
InsightAI Dataset Generator
Generates a realistic, diverse labeled dataset for training and evaluating
Sentiment, Emotion, Category, Priority, Spam, and Topic Modeling.
"""
import os
import json
import random
import pandas as pd

random.seed(42)

DATASET_TEMPLATES = [
    # Technical Issues - Negative / Frustration / High or Critical
    {
        "texts": [
            ("The application keeps crashing every time I try to export my report to PDF. Error code 500.", "Critical App Crash on PDF Export", 1, "Negative", "Frustration", "Technical Issue", "Critical"),
            ("Login page gives continuous timeout errors on Chrome and Firefox. Cannot access my dashboard.", "Authentication Timeout Issues", 1, "Negative", "Anger", "Technical Issue", "High"),
            ("Database sync failed and lost all our team's draft changes. This is catastrophic for our sprint.", "Data Sync Failure Lost Team Edits", 1, "Negative", "Anger", "Technical Issue", "Critical"),
            ("The latest update broke the mobile responsive navigation. Menu button does not respond to touch.", "Mobile Navigation Menu Unresponsive", 2, "Negative", "Frustration", "Technical Issue", "High"),
            ("Page load times have degraded significantly after 2 PM peak hours. Takes over 12 seconds to load.", "Severe Latency During Peak Traffic", 2, "Negative", "Frustration", "Technical Issue", "Medium"),
            ("API webhook responses are returning 502 Bad Gateway intermittently.", "Intermittent 502 Bad Gateway Webhook", 2, "Negative", "Disappointment", "Technical Issue", "High"),
            ("Minor glitch where dark mode toggles back to light mode on page refresh.", "Dark mode toggle resets on refresh", 3, "Neutral", "Disappointment", "Technical Issue", "Low"),
            ("WebSocket disconnects every 10 minutes requiring a full hard refresh.", "Frequent WebSocket drops", 2, "Negative", "Frustration", "Technical Issue", "Medium"),
            ("File upload fails silently for CSV files larger than 10MB without showing any error message.", "Silent file upload failure for large files", 2, "Negative", "Frustration", "Technical Issue", "Medium"),
            ("Memory leak observed when leaving the analytics dashboard open overnight.", "Memory leak on dashboard view", 2, "Negative", "Disappointment", "Technical Issue", "Medium")
        ]
    },
    # Payment Issues - Negative / Anger / Disappointment / High or Critical
    {
        "texts": [
            ("I was double billed for my monthly subscription! Charged twice on my credit card without consent.", "Double Charged for Monthly Subscription", 1, "Negative", "Anger", "Payment Issue", "Critical"),
            ("My corporate credit card was charged $499 but my account is still marked as suspended.", "Payment processed but account still locked", 1, "Negative", "Anger", "Payment Issue", "Critical"),
            ("Unable to download VAT invoice for our accounting department audit. Deadline is tomorrow.", "Missing VAT Invoices for Corporate Tax Audit", 2, "Negative", "Frustration", "Payment Issue", "High"),
            ("Stripe checkout failed with unclear generic error: Transaction cannot be processed.", "Checkout checkout payment gateway error", 1, "Negative", "Frustration", "Payment Issue", "High"),
            ("Discount promo code 'GROWTH20' was deducted at checkout but charged full price on card statement.", "Promotional discount not honored on final charge", 2, "Negative", "Disappointment", "Payment Issue", "High"),
            ("Refund request from two weeks ago has still not been credited to my bank account.", "Unresolved refund request pending 14 days", 1, "Negative", "Anger", "Payment Issue", "High"),
            ("Need to update billing contact email address but the portal fields are locked.", "Unable to update billing email", 3, "Neutral", "Disappointment", "Payment Issue", "Low"),
            ("Annual subscription autorenewed without sending the 7-day reminder notice.", "Auto-renewal charge without prior notice", 2, "Negative", "Frustration", "Payment Issue", "Medium"),
            ("Payment method currency was converted with excessive foreign exchange markup.", "Unexpected FX surcharge on billing", 2, "Negative", "Disappointment", "Payment Issue", "Medium")
        ]
    },
    # Product Quality - Positive / Satisfaction / Happiness or Negative / Disappointment
    {
        "texts": [
            ("InsightAI has transformed our team workflow! The UI is clean, blazing fast, and intuitive.", "Outstanding productivity booster for our operations", 5, "Positive", "Satisfaction", "Product Quality", "Low"),
            ("The AI sentiment predictions are remarkably accurate across customer tickets. Great job!", "Exceptional AI accuracy and time saver", 5, "Positive", "Happiness", "Product Quality", "Low"),
            ("Love the new dark navy theme and smooth chart transitions. Modern and delightful UX.", "Superb UI aesthetic and visual polish", 5, "Positive", "Happiness", "Product Quality", "Low"),
            ("The analytics charts give our executives the exact real-time visibility they needed.", "Executive analytics dashboard is fantastic", 5, "Positive", "Satisfaction", "Product Quality", "Low"),
            ("Build quality of the report export is top tier. Professional and ready for board meetings.", "Board-ready reports generated instantly", 5, "Positive", "Satisfaction", "Product Quality", "Low"),
            ("This is hands down the best feedback management software we have ever used. Highly recommend!", "Best feedback management tool on the market", 5, "Positive", "Happiness", "Product Quality", "Low"),
            ("Incredible performance and reliable uptime. Our entire organization is delighted with the speed.", "Incredible performance and reliable platform", 5, "Positive", "Satisfaction", "Product Quality", "Low"),
            ("Seamless onboarding and great developer experience. We were up and running in under 10 minutes.", "Seamless onboarding and top tier DX", 5, "Positive", "Happiness", "Product Quality", "Low"),
            ("The software feels sluggish compared to the previous version. Animations lag when scrolling.", "Performance drop and UI stutter in latest release", 2, "Negative", "Disappointment", "Product Quality", "Medium"),
            ("Data tables lack column resizing and sticky headers which makes analyzing large datasets cumbersome.", "Missing table ergonomics for large data", 3, "Neutral", "Disappointment", "Product Quality", "Medium"),
            ("Typography readability on smaller tablets could be improved, fonts look a bit cramped.", "Font scale and contrast issues on iPad", 3, "Neutral", "Disappointment", "Product Quality", "Low")
        ]
    },
    # Delivery Issues - Negative / Frustration / High
    {
        "texts": [
            ("Hardware security key shipment is 10 days late and tracking number shows invalid.", "Security token shipment severely delayed", 1, "Negative", "Anger", "Delivery Issue", "High"),
            ("Package arrived completely crushed and the RFID scanner inside was shattered.", "Hardware arrived damaged and broken", 1, "Negative", "Anger", "Delivery Issue", "High"),
            ("Courier marked package as delivered to front door but nothing was ever received.", "False delivery scan - package missing", 1, "Negative", "Frustration", "Delivery Issue", "High"),
            ("Onboarding welcome kit had missing access badges for our new hires.", "Missing items in company welcome box", 2, "Negative", "Disappointment", "Delivery Issue", "Medium"),
            ("Express overnight shipping was paid for but took 5 business days to arrive.", "Paid express delivery arrived late", 2, "Negative", "Frustration", "Delivery Issue", "Medium"),
            ("Tracking status has not updated from 'In Transit' for over a week.", "Stalled parcel tracking status", 2, "Negative", "Frustration", "Delivery Issue", "Medium"),
            ("Received the delivery today, packaging was intact and device works great.", "Prompt delivery in good condition", 5, "Positive", "Satisfaction", "Delivery Issue", "Low")
        ]
    },
    # Customer Support - Positive / Satisfaction or Negative / Anger / Frustration
    {
        "texts": [
            ("Support agent Sarah was phenomenal! She resolved my SSL configuration within 15 minutes.", "Exceptional and rapid support assistance", 5, "Positive", "Happiness", "Customer Support", "Low"),
            ("Agent David followed up proactively after our migration to ensure zero downtime. Outstanding!", "Proactive and dedicated support from David", 5, "Positive", "Satisfaction", "Customer Support", "Low"),
            ("Support team answered my question clearly within a few hours. Polite, patient, and very helpful.", "Courteous and reliable email support", 5, "Positive", "Satisfaction", "Customer Support", "Low"),
            ("Customer service was friendly, quick, and resolved our ticket with excellence.", "Wonderful customer support experience", 5, "Positive", "Happiness", "Customer Support", "Low"),
            ("Waited 45 minutes on live chat only to be disconnected without any answer.", "Appalling live chat wait time and disconnect", 1, "Negative", "Anger", "Customer Support", "High"),
            ("Support rep was condescending and refused to escalate my ticket to engineering.", "Rude and unhelpful customer service rep", 1, "Negative", "Anger", "Customer Support", "Critical"),
            ("Automated chatbot runs in endless loops and makes it impossible to speak to a human.", "Frustrating bot loop prevents human escalation", 2, "Negative", "Frustration", "Customer Support", "Medium"),
            ("Received a helpful template response but it did not address my specific custom domain issue.", "Generic canned response did not fix issue", 2, "Negative", "Disappointment", "Customer Support", "Medium")
        ]
    },
    # Feature Requests - Neutral / Positive / Low or Medium
    {
        "texts": [
            ("Would love to see native Slack and Microsoft Teams notification integrations for alerts.", "Feature Request: Slack and Teams integration", 4, "Positive", "Satisfaction", "Feature Request", "Medium"),
            ("Please add multi-factor authentication (MFA) via authenticator apps like Google Auth or Authy.", "Feature Request: TOTP MFA authenticator support", 4, "Positive", "Satisfaction", "Feature Request", "Medium"),
            ("It would be great to schedule automated weekly PDF reports sent directly to email subscribers.", "Feature Request: Scheduled email PDF reports", 4, "Positive", "Satisfaction", "Feature Request", "Low"),
            ("Can you add bulk feedback tagging and bulk status update actions in the management table?", "Feature Request: Bulk actions on feedback rows", 4, "Neutral", "Satisfaction", "Feature Request", "Medium"),
            ("Requesting custom webhook payload formatting so we can pipe events into Datadog seamlessly.", "Feature Request: Custom webhook payloads", 3, "Neutral", "Satisfaction", "Feature Request", "Low"),
            ("Support for dark mode scheduling based on system OS preferences would be awesome.", "Feature Request: Automatic system dark mode sync", 4, "Positive", "Happiness", "Feature Request", "Low"),
            ("Ability to export filtered feedback to Excel (XLSX) in addition to CSV format.", "Feature Request: Excel XLSX export support", 3, "Neutral", "Satisfaction", "Feature Request", "Low")
        ]
    },
    # General Complaints - Negative / Frustration / Disappointment
    {
        "texts": [
            ("Overall service reliability has been disappointing over the past quarter.", "Declining service reliability over last quarter", 2, "Negative", "Disappointment", "General Complaint", "Medium"),
            ("Pricing tiers changed without grandfathering existing early adopter plans.", "Sudden pricing tier restructuring unfair", 2, "Negative", "Anger", "General Complaint", "High"),
            ("Terms of service update is ambiguous regarding data retention and telemetry.", "Unclear privacy policy and telemetry terms", 2, "Negative", "Frustration", "General Complaint", "Medium"),
            ("The documentation is outdated and several code snippets no longer run on current versions.", "Outdated docs with broken code examples", 2, "Negative", "Disappointment", "General Complaint", "Medium"),
            ("Too many marketing popups inside the product interface while trying to get work done.", "Excessive in-app promotional banners", 2, "Negative", "Frustration", "General Complaint", "Low"),
            ("Account deletion process requires emailing support instead of a self-service button.", "Difficult account deletion workflow", 2, "Negative", "Frustration", "General Complaint", "Medium")
        ]
    },
    # Spam / Irrelevant / Promotional / Gibberish Examples
    {
        "spam": [
            ("BUY CHEAP VIAGRA AND BITCOIN NOW CLICK HTTP://SPAM-CRYPTO-CASINO.XYZ WIN 50000 DOLLARS", "FREE BITCOIN CASH BONUS WINNER", 5, "Positive", "Happiness", "General Complaint", "Low", True),
            ("Earn $5000 daily from home without working! Visit http://get-rich-quick-scheme.biz/register", "Make Money Fast Work From Home", 5, "Positive", "Happiness", "General Complaint", "Low", True),
            ("asdlkfj asdlkfj qwpeoiru qwerpoiu zxcmvn zxcmvn 1234567890", "asdlkfj qwer", 1, "Neutral", "Disappointment", "General Complaint", "Low", True),
            ("Best SEO services rank your website #1 on Google guaranteed WhatsApp +123456789", "Cheap SEO Backlinks Ranking Guaranteed", 5, "Positive", "Satisfaction", "General Complaint", "Low", True),
            ("CLICK HERE TO CLAIM YOUR FREE WALMART GIFT CARD IMMEDIATELY LIMITED TIME ONLY", "CLAIM FREE GIFT CARD BONUS", 5, "Positive", "Happiness", "General Complaint", "Low", True),
            ("test test test 123 123 test aaaaaa bbbbbb cccccc", "test test 123", 3, "Neutral", "Satisfaction", "General Complaint", "Low", True),
            ("Special discount replica luxury watches Rolex Gucci Prada click here now", "Luxury watches discount replica sale", 5, "Positive", "Satisfaction", "General Complaint", "Low", True)
        ]
    }
]

CUSTOMER_NAMES = [
    "Alex Johnson", "Elena Rostova", "Marcus Chen", "Sophia Patel", "Liam O'Connor",
    "Fatima Al-Mansoor", "Lucas Silva", "Aria Takahashi", "Noah Zimmerman", "Chloe Dubois",
    "Benjamin Wright", "Maya Lin", "Oliver Garcia", "Emma Johansson", "David Kim",
    "Isabella Rossi", "Jack Davies", "Ananya Sharma", "Mateo Hernandez", "Grace Kelly"
]

COMPANIES = ["Acme Corp", "TechFlow Inc", "Nexus Global", "Starlight Systems", "Quantum Logic", "FinEdge", "HealthCare Plus", "RetailPro"]

VARIATIONS = [
    "I've been noticing that ",
    "Just wanted to report: ",
    "Urgent issue: ",
    "To the product team: ",
    "Feedback regarding latest release: ",
    "Overall assessment: ",
    "Experience update: ",
    "Important notice: "
]

def format_email(name: str, company: str) -> str:
    cleaned_name = name.lower().replace(" ", ".").replace("'", "")
    cleaned_company = company.lower().replace(" ", "")
    return f"{cleaned_name}@{cleaned_company}.com"

def generate_dataset(n_samples=650):
    records = []
    
    # 1. Base categorized records
    for group in DATASET_TEMPLATES:
        if "texts" in group:
            for text, title, rating, sentiment, emotion, category, priority in group["texts"]:
                name = random.choice(CUSTOMER_NAMES)
                company = random.choice(COMPANIES)
                records.append({
                    "customer_name": name,
                    "customer_email": format_email(name, company),
                    "title": title,
                    "description": text,
                    "rating": rating,
                    "sentiment": sentiment,
                    "emotion": emotion,
                    "category": category,
                    "priority": priority,
                    "is_spam": False
                })
        elif "spam" in group:
            for text, title, rating, sentiment, emotion, category, priority, is_spam in group["spam"]:
                records.append({
                    "customer_name": "SpamBot",
                    "customer_email": "bot@promospamnetwork.net",
                    "title": title,
                    "description": text,
                    "rating": rating,
                    "sentiment": sentiment,
                    "emotion": emotion,
                    "category": category,
                    "priority": priority,
                    "is_spam": True
                })

    # 2. Synthesize realistic variations to reach ~650 high-quality samples
    base_pool = [r for r in records if not r["is_spam"]]
    spam_pool = [r for r in records if r["is_spam"]]

    while len(records) < n_samples:
        if random.random() < 0.12:  # ~12% spam
            template = random.choice(spam_pool)
            records.append({
                "customer_name": f"PromoUser{random.randint(100, 999)}",
                "customer_email": f"promo{random.randint(100, 999)}@disposable-mail.org",
                "title": f"{template['title']} #{random.randint(10, 99)}",
                "description": f"{random.choice(['URGENT: ', 'SPECIAL OFFER: ', 'DEAL: '])}{template['description']} [ref-{random.randint(1000, 9999)}]",
                "rating": template["rating"],
                "sentiment": template["sentiment"],
                "emotion": template["emotion"],
                "category": template["category"],
                "priority": template["priority"],
                "is_spam": True
            })
        else:
            base = random.choice(base_pool)
            prefix = random.choice(VARIATIONS)
            name = random.choice(CUSTOMER_NAMES)
            company = random.choice(COMPANIES)
            
            # Add minor natural lexical modifications
            desc = base["description"]
            if random.random() < 0.4:
                desc = f"{prefix}{desc}"
            if random.random() < 0.2:
                desc += f" Please address this as soon as possible for our team at {company}."

            records.append({
                "customer_name": name,
                "customer_email": format_email(name, company),
                "title": base["title"],
                "description": desc,
                "rating": base["rating"],
                "sentiment": base["sentiment"],
                "emotion": base["emotion"],
                "category": base["category"],
                "priority": base["priority"],
                "is_spam": False
            })

    df = pd.DataFrame(records)
    # Shuffle
    df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    return df

if __name__ == "__main__":
    out_dir = os.path.join(os.path.dirname(__file__), "..", "datasets")
    os.makedirs(out_dir, exist_ok=True)
    df = generate_dataset(700)
    out_path = os.path.join(out_dir, "feedback_training_data.csv")
    df.to_csv(out_path, index=False)
    print(f"Generated {len(df)} samples dataset at {out_path}")
    print("\nClass distributions:")
    print("Sentiment:\n", df["sentiment"].value_counts())
    print("\nEmotion:\n", df["emotion"].value_counts())
    print("\nCategory:\n", df["category"].value_counts())
    print("\nPriority:\n", df["priority"].value_counts())
    print("\nIs Spam:\n", df["is_spam"].value_counts())
