# WisdomTable Archetype Model Build

This build replaces famous-name advisors with original WisdomTable archetypal “seats at the table.”

## Key changes
- No named famous living/historical advisors in the app UI
- Original seats such as The Shepherd, The Sage, The Value Investor, The Retirement Planner, The Statesman, The Caregiver, The Truth Teller, Future Self, and Devil's Advocate
- Updated ready-made tables
- Prompt rule: do not simulate, imitate, or imply endorsement from real people
- Safety architecture retained: dignity, hope, agency, and practical next steps
- Current hero image retained temporarily until a new archetype-based image is created

## Run
```bash
pip install -r requirements.txt
streamlit run app.py --server.port 8515
```

## Streamlit Cloud Secrets
```toml
OPENAI_API_KEY = "your-api-key-here"
```
