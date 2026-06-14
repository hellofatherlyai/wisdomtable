# WisdomTable Safety Architecture Build

This build integrates the WisdomTable safety and hope architecture into the system prompt.

## Added to the core prompt layer

- Permanent WisdomTable Safety Charter
- Dignity-preserving guidance rules
- Hope and agency requirements
- Required “What Gives Reason For Hope” section
- Required “Your Next Best Step” section
- Required Hope & Action Check
- Crisis-sensitive instruction layer
- Safer guidance for regret, failure, money stress, aging, family conflict, retirement, faith, and life transitions

## Core design principle

WisdomTable should help people face reality honestly while preserving hope, dignity, agency, and safety.

It should never leave the user feeling desperate, depressed, unworthy, anxious, hopeless, or like they would want to harm themselves.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py --server.port 8515
```

## Streamlit Cloud secrets

Add this in Streamlit App Settings > Secrets:

```toml
OPENAI_API_KEY = "your-api-key-here"
```

## Upload to GitHub

Include:

```text
app.py
requirements.txt
README.md
assets/
  wisdomtable_icon.png
```

## Hero image build update

This version integrates `assets/wisdomtable_hero.png` as the primary homepage hero image.

Design changes:
- Full-width cinematic hero image
- Dark overlay for readable headline text
- Empty-chair concept becomes the central brand story
- Removed the tacked-on sidebar logo treatment
- Removed floating advisor bubbles from the homepage
- Kept the icon/seal for loading and session result branding


## v2 update

The same splash image is now used on the Try the App page in a more subtle way:
- softer overlay
- lighter treatment
- shorter hero area
- text-focused decision prompt
- less dramatic than the homepage hero


## v3 update

Homepage hero text no longer covers the people at the table.

Changes:
- Splash image displays cleanly with only a small top-left badge
- Main headline/question moved into a separate card below the image
- Image remains the emotional centerpiece
- People at the table stay visible and unobstructed
