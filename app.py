import os
import re
import csv
import base64
from datetime import datetime
from pathlib import Path

import streamlit as st
from openai import OpenAI


APP_NAME = "WisdomTable"
APP_TAGLINE = "Get wise perspective when life feels too big to think through alone."
DATA_DIR = Path("data")
ASSET_DIR = Path("assets")
LOGO_PATH = ASSET_DIR / "wisdomtable_icon.png"
HERO_PATH = ASSET_DIR / "wisdomtable_hero.png"
LEADS_FILE = DATA_DIR / "wisdomtable_leads.csv"


ADVISORS = {
    "Faith & Meaning": {
        "Jesus": "Love, mercy, truth, forgiveness, humility, prayer, obedience to God, and the Kingdom of God.",
        "King Solomon": "Wisdom, prudence, stewardship, consequences, humility, and the fear of God.",
        "The Apostle Paul": "Calling, perseverance, sacrifice, love, grace, and spiritual maturity.",
        "C.S. Lewis": "Meaning, virtue, temptation, eternity, imagination, and moral clarity.",
        "Billy Graham": "Faith, repentance, hope, integrity, simplicity, and pointing people toward Christ.",
        "Dietrich Bonhoeffer": "Costly grace, courage, discipleship, moral responsibility, and faithfulness under pressure.",
        "Mother Teresa": "Compassion, humility, service, dignity, sacrifice, and caring for the overlooked.",
        "Compassionate Pastor": "Grace, relationships, prayer, healing, and faithful next steps.",
    },
    "Leadership & Courage": {
        "Abraham Lincoln": "Duty, patience, reconciliation, humility, and doing the right thing under pressure.",
        "Theodore Roosevelt": "Courage, discipline, effort, action, and getting into the arena.",
        "Winston Churchill": "Perseverance, clarity, conviction, and courage during uncertainty.",
        "George Washington": "Character, restraint, duty, public trust, and long-term responsibility.",
        "Dwight D. Eisenhower": "Calm command, planning, coordination, strategy, and disciplined execution.",
        "Nelson Mandela": "Forgiveness, endurance, dignity, justice, and leading beyond bitterness.",
        "Benjamin Franklin": "Habits, experiments, thrift, usefulness, civic wisdom, and self-improvement.",
    },
    "Business & Wealth": {
        "Warren Buffett": "Patience, margin of safety, long-term value, risk awareness, and avoiding foolish mistakes.",
        "Charlie Munger": "Mental models, incentives, patience, avoiding stupidity, and multidisciplinary wisdom.",
        "Jeff Bezos": "Customer obsession, long-term thinking, experimentation, and scalable systems.",
        "Steve Jobs": "Simplicity, taste, courage, focus, and building something remarkable.",
        "Ray Dalio": "Principles, radical truth, cycles, risk balancing, and decision process.",
        "Sam Walton": "Serving customers, frugality, execution, humility, and practical innovation.",
        "Financial Planner": "Cash flow, taxes, risk, retirement timing, tradeoffs, and practical next steps.",
    },
    "Personal Growth": {
        "James Clear": "Tiny habits, identity, systems, compounding improvement, and behavior change.",
        "Stephen Covey": "Character, priorities, proactive living, relationships, and long-term effectiveness.",
        "Viktor Frankl": "Meaning, responsibility, suffering, hope, and choosing one's response.",
        "Dale Carnegie": "Encouragement, influence, empathy, listening, and human connection.",
        "Tough Love Coach": "Responsibility, action, discipline, directness, and honest self-assessment.",
        "Compassionate Mentor": "Empathy, healing, self-awareness, encouragement, and sustainable change.",
    },
    "Innovation & Creativity": {
        "Leonardo da Vinci": "Curiosity, observation, imagination, experimentation, and connecting disciplines.",
        "Thomas Edison": "Persistence, testing, iteration, practical invention, and commercializing ideas.",
        "Nikola Tesla": "Imagination, bold possibility, originality, engineering, and long-range vision.",
    },
    "Relationships & Family": {
        "Loving Father": "Presence, patience, encouragement, protection, and long-term family trust.",
        "Wise Grandfather": "Perspective, legacy, patience, stories, and what matters over a lifetime.",
        "Compassionate Grandmother": "Nurture, forgiveness, family connection, and the heart behind the issue.",
        "Marriage Counselor": "Communication, repair, trust, emotional safety, and shared expectations.",
        "Family Therapist": "Patterns, boundaries, family roles, emotional honesty, and healthier interaction.",
        "Trusted Pastor": "Prayer, wisdom, accountability, compassion, Scripture, and practical care.",
    },
    "Secret Weapons": {
        "Future Self": "Long-term regret, meaning, relationships, health, and what will matter later.",
        "Future Grandchild": "Legacy, presence, stories, values, and what family remembers.",
        "Younger Self": "Forgotten dreams, courage, innocence, hopes, and promises made long ago.",
        "The Person Most Affected": "Empathy, ripple effects, relational consequences, and fairness.",
        "Best Friend": "Encouragement, truth-telling, personal history, and what the user may not be seeing.",
        "Devil's Advocate": "Weak assumptions, hidden risks, alternative explanations, and uncomfortable truths.",
    },
}


BOARD_TEMPLATES = {
    "What would wise Christian counsel say?": [
        "Jesus", "King Solomon", "The Apostle Paul", "C.S. Lewis", "Billy Graham", "Future Self"
    ],
    "Should I retire?": [
        "Warren Buffett", "Charlie Munger", "Financial Planner", "Jesus", "Future Self", "Devil's Advocate"
    ],
    "How do I repair what feels broken?": [
        "Jesus", "Compassionate Pastor", "Loving Father", "Marriage Counselor", "Family Therapist", "Best Friend"
    ],
    "What’s my next chapter?": [
        "Jesus", "C.S. Lewis", "Viktor Frankl", "Future Self", "Younger Self", "Compassionate Mentor"
    ],
    "Do I have the courage to lead?": [
        "Abraham Lincoln", "Theodore Roosevelt", "Winston Churchill", "Nelson Mandela", "Benjamin Franklin"
    ],
    "Should I build this?": [
        "Steve Jobs", "Jeff Bezos", "Warren Buffett", "Sam Walton", "James Clear", "Devil's Advocate"
    ],
    "What will I regret not doing?": [
        "Future Self", "Future Grandchild", "Younger Self", "Jesus", "Viktor Frankl", "Devil's Advocate"
    ],
}


BOARD_DESCRIPTIONS = {
    "What would wise Christian counsel say?": "For decisions that need faith, humility, mercy, truth, and eternal perspective.",
    "Should I retire?": "For money, timing, purpose, risk, family impact, and the life you actually want.",
    "How do I repair what feels broken?": "For marriage, adult children, aging parents, forgiveness, reconciliation, and honest next steps.",
    "What’s my next chapter?": "For meaning, calling, legacy, identity, and moving forward when life is changing.",
    "Do I have the courage to lead?": "For hard calls, conflict, responsibility, pressure, and standing firm.",
    "Should I build this?": "For business ideas, creative work, risk, focus, execution, and momentum.",
    "What will I regret not doing?": "For choices that need a long view, legacy perspective, and honest reflection.",
}


def image_to_base64(path: Path) -> str:
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def setup_page():
    st.set_page_config(page_title=APP_NAME, page_icon="🪑", layout="wide")
    logo_b64 = image_to_base64(LOGO_PATH)

    seal_css = ""
    if logo_b64:
        seal_css = f"""
        .council-seal {{
            width: 122px;
            height: 122px;
            margin: 0 auto 1rem auto;
            border-radius: 999px;
            background:
                linear-gradient(145deg, rgba(255,255,255,.30), rgba(255,255,255,.06)),
                url("data:image/png;base64,{logo_b64}");
            background-size: cover;
            background-position: center;
            border: 1px solid rgba(255,255,255,.36);
            box-shadow:
                0 0 0 10px rgba(255,255,255,.08),
                0 24px 70px rgba(15,23,42,.24),
                inset 0 0 22px rgba(255,255,255,.18);
            position: relative;
        }}
        .council-seal::before {{
            content: "";
            position: absolute;
            inset: -18px;
            border: 1px solid rgba(255,255,255,.18);
            border-radius: 999px;
        }}
        .council-seal::after {{
            content: "";
            position: absolute;
            inset: -34px;
            border: 1px dashed rgba(255,255,255,.18);
            border-radius: 999px;
        }}
        .gather-seal {{
            width: 110px;
            height: 110px;
            border-radius: 999px;
            object-fit: cover;
            box-shadow: 0 18px 42px rgba(15,23,42,.20);
            margin-bottom: .8rem;
        }}
        .session-seal {{
            width: 76px;
            height: 76px;
            border-radius: 999px;
            object-fit: cover;
            box-shadow: 0 14px 35px rgba(15,23,42,.15);
        }}
        """

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}

        .block-container {{
            padding-top: 1.25rem;
            padding-bottom: 4rem;
            max-width: 1200px;
        }}

        div[data-testid="stAppViewContainer"] {{
            background:
                radial-gradient(circle at top left, rgba(251, 191, 36, .20), transparent 30%),
                radial-gradient(circle at top right, rgba(167, 139, 250, .18), transparent 30%),
                linear-gradient(180deg, #fff7ed 0%, #ffffff 38%, #f8fafc 100%);
        }}

        div[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #1e1b4b 0%, #312e81 42%, #0f172a 100%);
            color: white;
        }}

        div[data-testid="stSidebar"] * {{
            color: white !important;
        }}

        .sidebar-brand {{
            padding: .6rem 0 1rem 0;
            border-bottom: 1px solid rgba(255,255,255,.16);
            margin-bottom: 1rem;
        }}
        .sidebar-brand-title {{
            font-size: 1.65rem;
            font-weight: 900;
            letter-spacing: -.05em;
            margin-bottom: .15rem;
        }}
        .sidebar-brand-subtitle {{
            font-size: .92rem;
            line-height: 1.35;
            opacity: .82;
        }}

        .hero {{
            position: relative;
            overflow: hidden;
            color: white;
            border-radius: 36px;
            padding: 3.25rem 2.4rem 3rem 2.4rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 24px 70px rgba(79, 70, 229, .28);
            background:
                radial-gradient(circle at 82% 22%, rgba(251, 191, 36, .56), transparent 18%),
                radial-gradient(circle at 16% 78%, rgba(45, 212, 191, .32), transparent 25%),
                linear-gradient(135deg, #4f46e5 0%, #7c3aed 42%, #db2777 100%);
            text-align: center;
        }}

        .hero::before {{
            content: "Jesus";
            position: absolute;
            top: 64px;
            left: 17%;
            padding: .45rem .8rem;
            border-radius: 999px;
            background: rgba(255,255,255,.14);
            border: 1px solid rgba(255,255,255,.20);
            font-weight: 800;
            color: rgba(255,255,255,.86);
        }}
        .hero::after {{
            content: "Future Self";
            position: absolute;
            bottom: 58px;
            right: 14%;
            padding: .45rem .8rem;
            border-radius: 999px;
            background: rgba(255,255,255,.14);
            border: 1px solid rgba(255,255,255,.20);
            font-weight: 800;
            color: rgba(255,255,255,.86);
        }}
        .orbit-label-left {{
            position: absolute;
            bottom: 80px;
            left: 12%;
            padding: .45rem .8rem;
            border-radius: 999px;
            background: rgba(255,255,255,.14);
            border: 1px solid rgba(255,255,255,.20);
            font-weight: 800;
            color: rgba(255,255,255,.86);
        }}
        .orbit-label-right {{
            position: absolute;
            top: 86px;
            right: 16%;
            padding: .45rem .8rem;
            border-radius: 999px;
            background: rgba(255,255,255,.14);
            border: 1px solid rgba(255,255,255,.20);
            font-weight: 800;
            color: rgba(255,255,255,.86);
        }}

        {seal_css}

        .hero-content {{
            position: relative;
            z-index: 2;
            max-width: 870px;
            margin: 0 auto;
        }}

        .eyebrow {{
            display: inline-block;
            background: rgba(255,255,255,.16);
            border: 1px solid rgba(255,255,255,.24);
            color: #fff7ed;
            border-radius: 999px;
            padding: .45rem .85rem;
            margin-bottom: .9rem;
            font-weight: 800;
            font-size: .9rem;
        }}

        .hero h1 {{
            font-size: 4.35rem;
            line-height: .96;
            margin: 0 0 .7rem 0;
            font-weight: 900;
            letter-spacing: -0.07em;
        }}

        .hero h2 {{
            font-size: 2rem;
            line-height: 1.15;
            max-width: 760px;
            margin: 0 auto .9rem auto;
            font-weight: 850;
        }}

        .hero p {{
            font-size: 1.15rem;
            color: #fff7ed;
            max-width: 760px;
            margin: 0 auto 1.25rem auto;
        }}

        .hero-badges span {{
            display: inline-block;
            background: rgba(255,255,255,.18);
            border: 1px solid rgba(255,255,255,.28);
            border-radius: 999px;
            padding: .45rem .75rem;
            margin: .25rem .25rem .25rem 0;
            font-size: .92rem;
            font-weight: 700;
        }}


        .image-hero {{
            position: relative;
            overflow: hidden;
            border-radius: 36px;
            min-height: 560px;
            margin-bottom: 1.5rem;
            box-shadow: 0 28px 80px rgba(15,23,42,.30);
            background-size: cover;
            background-position: center;
            display: flex;
            align-items: center;
        }}

        .image-hero::before {{
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(90deg, rgba(15,23,42,.78) 0%, rgba(15,23,42,.56) 42%, rgba(15,23,42,.18) 100%),
                linear-gradient(180deg, rgba(15,23,42,.12) 0%, rgba(15,23,42,.32) 100%);
            z-index: 1;
        }}

        .image-hero-content {{
            position: relative;
            z-index: 2;
            max-width: 620px;
            padding: 3.2rem;
            color: white;
            text-align: left;
        }}

        .image-hero-content h1 {{
            font-size: 4.15rem;
            line-height: .98;
            margin: 0 0 .85rem 0;
            font-weight: 900;
            letter-spacing: -0.07em;
            color: white;
        }}

        .image-hero-content h2 {{
            font-size: 1.8rem;
            line-height: 1.16;
            margin: 0 0 1rem 0;
            font-weight: 850;
            color: #fff7ed;
        }}

        .image-hero-content p {{
            font-size: 1.12rem;
            color: #ffedd5;
            margin-bottom: 1.25rem;
            line-height: 1.55;
        }}

        .hero-note {{
            display: inline-block;
            background: rgba(255,255,255,.16);
            border: 1px solid rgba(255,255,255,.24);
            color: #fff7ed;
            border-radius: 999px;
            padding: .48rem .88rem;
            margin-bottom: 1rem;
            font-weight: 800;
            font-size: .92rem;
            backdrop-filter: blur(8px);
        }}



        .clean-home-hero {{
            position: relative;
            overflow: hidden;
            border-radius: 36px;
            min-height: 560px;
            margin-bottom: 0;
            box-shadow: 0 28px 80px rgba(15,23,42,.28);
            background-size: cover;
            background-position: center;
        }}

        .clean-home-hero::before {{
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(180deg, rgba(15,23,42,.08) 0%, rgba(15,23,42,.08) 55%, rgba(15,23,42,.36) 100%);
            z-index: 1;
            pointer-events: none;
        }}

        .home-hero-pill {{
            position: absolute;
            z-index: 2;
            left: 28px;
            top: 28px;
            display: inline-block;
            background: rgba(15,23,42,.48);
            border: 1px solid rgba(255,255,255,.22);
            color: #fff7ed;
            border-radius: 999px;
            padding: .5rem .9rem;
            font-weight: 850;
            font-size: .92rem;
            backdrop-filter: blur(10px);
        }}

        .home-headline-card {{
            position: relative;
            z-index: 3;
            margin: -34px auto 1.7rem auto;
            max-width: 960px;
            background: linear-gradient(135deg, #ffffff 0%, #fff7ed 100%);
            border: 1px solid #fed7aa;
            border-radius: 28px;
            padding: 1.7rem 2rem;
            box-shadow: 0 18px 52px rgba(15,23,42,.16);
            text-align: center;
        }}

        .home-headline-card h1 {{
            font-size: 3.15rem;
            line-height: 1;
            margin: 0 0 .65rem 0;
            font-weight: 900;
            letter-spacing: -0.065em;
            color: #111827;
        }}

        .home-headline-card h2 {{
            font-size: 1.42rem;
            line-height: 1.25;
            margin: 0 auto .75rem auto;
            max-width: 780px;
            font-weight: 800;
            color: #334155;
        }}

        .home-headline-card p {{
            font-size: 1.05rem;
            color: #64748b;
            line-height: 1.55;
            max-width: 820px;
            margin: 0 auto 1rem auto;
        }}

        .home-badges span {{
            display: inline-block;
            background: rgba(124,58,237,.10);
            border: 1px solid rgba(124,58,237,.18);
            color: #5b21b6;
            border-radius: 999px;
            padding: .42rem .72rem;
            margin: .2rem;
            font-size: .88rem;
            font-weight: 800;
        }}

        @media (max-width: 900px) {{
            .clean-home-hero {{
                min-height: 420px;
                background-position: center;
            }}
            .home-headline-card {{
                margin-top: -22px;
                padding: 1.35rem;
            }}
            .home-headline-card h1 {{
                font-size: 2.35rem;
            }}
            .home-headline-card h2 {{
                font-size: 1.18rem;
            }}
        }}

        .try-image-hero {{
            position: relative;
            overflow: hidden;
            border-radius: 30px;
            min-height: 330px;
            margin-bottom: 1.4rem;
            box-shadow: 0 18px 52px rgba(15,23,42,.18);
            background-size: cover;
            background-position: center 48%;
            display: flex;
            align-items: center;
        }}

        .try-image-hero::before {{
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(90deg, rgba(255,247,237,.94) 0%, rgba(255,247,237,.82) 44%, rgba(255,247,237,.52) 100%),
                linear-gradient(180deg, rgba(255,255,255,.10) 0%, rgba(255,255,255,.38) 100%);
            z-index: 1;
        }}

        .try-image-hero-content {{
            position: relative;
            z-index: 2;
            max-width: 660px;
            padding: 2.2rem;
            color: #111827;
            text-align: left;
        }}

        .try-image-hero-content h1 {{
            font-size: 3.05rem;
            line-height: 1;
            margin: 0 0 .75rem 0;
            font-weight: 900;
            letter-spacing: -0.06em;
            color: #111827;
        }}

        .try-image-hero-content p {{
            font-size: 1.1rem;
            color: #334155;
            line-height: 1.52;
            margin-bottom: 0;
        }}

        .try-note {{
            display: inline-block;
            background: rgba(124,58,237,.10);
            border: 1px solid rgba(124,58,237,.20);
            color: #5b21b6;
            border-radius: 999px;
            padding: .44rem .82rem;
            margin-bottom: .85rem;
            font-weight: 850;
            font-size: .9rem;
        }}

        @media (max-width: 900px) {{
    
        .clean-home-hero {{
            position: relative;
            overflow: hidden;
            border-radius: 36px;
            min-height: 560px;
            margin-bottom: 0;
            box-shadow: 0 28px 80px rgba(15,23,42,.28);
            background-size: cover;
            background-position: center;
        }}

        .clean-home-hero::before {{
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(180deg, rgba(15,23,42,.08) 0%, rgba(15,23,42,.08) 55%, rgba(15,23,42,.36) 100%);
            z-index: 1;
            pointer-events: none;
        }}

        .home-hero-pill {{
            position: absolute;
            z-index: 2;
            left: 28px;
            top: 28px;
            display: inline-block;
            background: rgba(15,23,42,.48);
            border: 1px solid rgba(255,255,255,.22);
            color: #fff7ed;
            border-radius: 999px;
            padding: .5rem .9rem;
            font-weight: 850;
            font-size: .92rem;
            backdrop-filter: blur(10px);
        }}

        .home-headline-card {{
            position: relative;
            z-index: 3;
            margin: -34px auto 1.7rem auto;
            max-width: 960px;
            background: linear-gradient(135deg, #ffffff 0%, #fff7ed 100%);
            border: 1px solid #fed7aa;
            border-radius: 28px;
            padding: 1.7rem 2rem;
            box-shadow: 0 18px 52px rgba(15,23,42,.16);
            text-align: center;
        }}

        .home-headline-card h1 {{
            font-size: 3.15rem;
            line-height: 1;
            margin: 0 0 .65rem 0;
            font-weight: 900;
            letter-spacing: -0.065em;
            color: #111827;
        }}

        .home-headline-card h2 {{
            font-size: 1.42rem;
            line-height: 1.25;
            margin: 0 auto .75rem auto;
            max-width: 780px;
            font-weight: 800;
            color: #334155;
        }}

        .home-headline-card p {{
            font-size: 1.05rem;
            color: #64748b;
            line-height: 1.55;
            max-width: 820px;
            margin: 0 auto 1rem auto;
        }}

        .home-badges span {{
            display: inline-block;
            background: rgba(124,58,237,.10);
            border: 1px solid rgba(124,58,237,.18);
            color: #5b21b6;
            border-radius: 999px;
            padding: .42rem .72rem;
            margin: .2rem;
            font-size: .88rem;
            font-weight: 800;
        }}

        @media (max-width: 900px) {{
            .clean-home-hero {{
                min-height: 420px;
                background-position: center;
            }}
            .home-headline-card {{
                margin-top: -22px;
                padding: 1.35rem;
            }}
            .home-headline-card h1 {{
                font-size: 2.35rem;
            }}
            .home-headline-card h2 {{
                font-size: 1.18rem;
            }}
        }}

        .try-image-hero {{
                min-height: 360px;
                background-position: center;
            }}
            .try-image-hero-content {{
                padding: 1.7rem;
            }}
            .try-image-hero-content h1 {{
                font-size: 2.45rem;
            }}
        }}

        .hero-fallback {{
            background:
                radial-gradient(circle at 82% 22%, rgba(251, 191, 36, .56), transparent 18%),
                radial-gradient(circle at 16% 78%, rgba(45, 212, 191, .32), transparent 25%),
                linear-gradient(135deg, #4f46e5 0%, #7c3aed 42%, #db2777 100%);
        }}

        @media (max-width: 900px) {{
            .image-hero {{
                min-height: 520px;
                background-position: center;
            }}
            .image-hero-content {{
                padding: 2rem;
            }}
            .image-hero-content h1 {{
                font-size: 3rem;
            }}
            .image-hero-content h2 {{
                font-size: 1.35rem;
            }}
        }}

        .gradient-card {{
            border-radius: 24px;
            padding: 1.3rem;
            height: 100%;
            color: white;
            box-shadow: 0 14px 40px rgba(15,23,42,.12);
        }}

        .g1 {{ background: linear-gradient(135deg, #f97316, #ec4899); }}
        .g2 {{ background: linear-gradient(135deg, #06b6d4, #2563eb); }}
        .g3 {{ background: linear-gradient(135deg, #22c55e, #14b8a6); }}

        .gradient-card h3 {{
            color: white;
            font-size: 1.45rem;
            margin-bottom: .4rem;
        }}

        .gradient-card p {{
            color: rgba(255,255,255,.92);
            font-size: 1rem;
        }}

        .big-question {{
            background: linear-gradient(135deg, #fff 0%, #fef3c7 100%);
            border: 2px solid #fbbf24;
            border-radius: 26px;
            padding: 1.4rem;
            margin-top: 1rem;
            box-shadow: 0 12px 30px rgba(251,191,36,.14);
        }}

        .advisor-card {{
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            border: 1px solid #e2e8f0;
            border-left: 5px solid #8b5cf6;
            border-radius: 16px;
            padding: .9rem 1rem;
            margin-bottom: .7rem;
        }}

        .advisor-name {{
            font-weight: 800;
            color: #111827;
            margin-bottom: .15rem;
        }}

        .advisor-desc {{
            color: #475569;
            font-size: .9rem;
        }}

        .selected-box {{
            background: rgba(255,255,255,.90);
            border: 1px solid #e2e8f0;
            border-radius: 24px;
            padding: 1.1rem;
            box-shadow: 0 12px 35px rgba(15,23,42,.08);
        }}

        .section-title {{
            font-size: 2rem;
            font-weight: 900;
            letter-spacing: -0.04em;
            color: #111827;
            margin-top: 1.2rem;
            margin-bottom: .6rem;
        }}

        .muted {{
            color: #64748b;
            font-size: 1rem;
        }}

        .email-box {{
            background: linear-gradient(135deg, #1e293b, #312e81);
            color: white;
            border-radius: 28px;
            padding: 1.4rem;
            box-shadow: 0 18px 45px rgba(30,41,59,.22);
        }}

        .email-box h3, .email-box p, .email-box label {{
            color: white !important;
        }}

        .session-header {{
            display: flex;
            gap: 1rem;
            align-items: center;
            background: linear-gradient(135deg, #ffffff 0%, #fff7ed 100%);
            border: 1px solid #fed7aa;
            border-radius: 24px;
            padding: 1rem 1.2rem;
            margin-top: 1rem;
            margin-bottom: 1rem;
            box-shadow: 0 12px 35px rgba(15,23,42,.08);
        }}

        .session-title {{
            font-size: 1.7rem;
            font-weight: 900;
            letter-spacing: -0.04em;
            color: #111827;
            margin: 0;
        }}

        .session-subtitle {{
            color: #64748b;
            margin-top: .15rem;
        }}

        .gathering-box {{
            text-align: center;
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 28px;
            padding: 1.4rem;
            box-shadow: 0 12px 35px rgba(15,23,42,.08);
            margin: 1.2rem 0;
        }}

        .footer-note {{
            color: #64748b;
            font-size: .85rem;
            margin-top: 2rem;
        }}

        div.stButton > button:first-child {{
            border-radius: 999px;
            font-weight: 800;
            min-height: 3.1rem;
            background: linear-gradient(135deg, #f97316, #db2777);
            border: none;
            color: white;
            box-shadow: 0 10px 25px rgba(219,39,119,.2);
        }}

        div.stDownloadButton > button {{
            border-radius: 999px;
            font-weight: 800;
        }}

        .stTextArea textarea, .stTextInput input {{
            border-radius: 16px;
        }}

        @media (max-width: 900px) {{
            .hero::before, .hero::after, .orbit-label-left, .orbit-label-right {{
                display: none;
            }}
            .hero h1 {{
                font-size: 3rem;
            }}
            .hero h2 {{
                font-size: 1.45rem;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def is_valid_email(email):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email or "") is not None


def save_lead(email, first_name="", interest="", source="landing_page"):
    DATA_DIR.mkdir(exist_ok=True)
    file_exists = LEADS_FILE.exists()
    existing = set()

    if file_exists:
        with open(LEADS_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing.add(row.get("email", "").strip().lower())

    email_clean = email.strip().lower()
    if email_clean in existing:
        return "duplicate"

    with open(LEADS_FILE, "a", newline="", encoding="utf-8") as f:
        fieldnames = ["created_at", "email", "first_name", "interest", "source"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "email": email_clean,
            "first_name": first_name.strip(),
            "interest": interest.strip(),
            "source": source,
        })
    return "saved"


def lead_capture_box(location="landing"):
    st.markdown('<div class="email-box">', unsafe_allow_html=True)
    st.markdown("### Be one of the first to try it")
    st.markdown("Join the beta list and get early access when the public site opens.")

    with st.form(f"lead_form_{location}", clear_on_submit=False):
        first_name = st.text_input("First name", key=f"first_name_{location}")
        email = st.text_input("Email address", key=f"email_{location}")
        interest = st.selectbox(
            "What kind of advice would you come for?",
            [
                "A life decision",
                "Christian wisdom",
                "Retirement clarity",
                "Family or marriage",
                "Leadership",
                "Starting something new",
                "I’m not sure yet",
            ],
            key=f"interest_{location}",
        )
        submitted = st.form_submit_button("Save my spot", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        if not is_valid_email(email):
            st.error("Enter a valid email address.")
        else:
            result = save_lead(email, first_name, interest, source=location)
            if result == "duplicate":
                st.info("You're already on the list.")
            else:
                st.success("You're on the list.")


def council_seal_html():
    if LOGO_PATH.exists():
        return '<div class="council-seal"></div>'
    return '<div class="council-seal" style="background: radial-gradient(circle, #fbbf24, #7c3aed);"></div>'



def hero_image_style():
    if HERO_PATH.exists():
        hero_b64 = image_to_base64(HERO_PATH)
        return f'background-image: url("data:image/png;base64,{hero_b64}");'
    return ""


def homepage_hero():
    style = hero_image_style()
    fallback_class = "" if style else " hero-fallback"
    st.markdown(
        f"""
        <div class="clean-home-hero{fallback_class}" style='{style}'>
            <div class="home-hero-pill">An empty chair is waiting</div>
        </div>

        <div class="home-headline-card">
            <h1>You don’t have to decide alone.</h1>
            <h2>Bring life’s biggest questions to a table of wisdom, faith, experience, and perspective.</h2>
            <p>WisdomTable helps you slow down, hear different viewpoints, and leave with clarity, courage, hope, and a practical next step.</p>
            <div class="home-badges">
                <span>Faith</span>
                <span>Retirement</span>
                <span>Family</span>
                <span>Leadership</span>
                <span>Purpose</span>
                <span>Legacy</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def landing_page():
    homepage_hero()

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="gradient-card g1"><h3>What decision are you carrying?</h3><p>Start with the problem that feels too personal, emotional, or expensive to rush.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="gradient-card g2"><h3>Who should sit at the table?</h3><p>Choose voices of faith, leadership, money, family, purpose, and honest challenge.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="gradient-card g3"><h3>Leave with your next step</h3><p>Get perspective, disagreement, agreement, and a practical path forward.</p></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">This is for you if...</div>', unsafe_allow_html=True)

    left, right = st.columns([1.35, 1])
    with left:
        st.markdown(
            """
            <div class="big-question">
                <h3>You are facing a decision that feels personal, emotional, spiritual, or expensive.</h3>
                <p class="muted">Not every question needs a spreadsheet. Sometimes you need perspective. WisdomTable helps you hear the issue through different lenses before you act.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### People might come asking:")
        st.markdown(
            """
            - Should I retire, keep working, or start something new?
            - How should I respond to this family conflict?
            - What would wise Christian counsel say about this?
            - Am I being fearful, wise, selfish, or faithful?
            - What will I wish I had done ten years from now?
            """
        )

    with right:
        lead_capture_box("landing_page")


def advisor_lookup():
    lookup = {}
    for category, advisors in ADVISORS.items():
        for name, desc in advisors.items():
            lookup[name] = (category, desc)
    return lookup


def build_board_selector():
    st.markdown('<div class="section-title">Who would you want at the table?</div>', unsafe_allow_html=True)
    st.caption("Start with the question you are carrying. The board is simply the lens.")

    template_names = list(BOARD_TEMPLATES.keys())
    choice = st.radio(
        "Ready-made boards",
        template_names + ["Build my own"],
        label_visibility="collapsed",
    )

    if choice != "Build my own":
        st.info(BOARD_DESCRIPTIONS.get(choice, ""))

    defaults = BOARD_TEMPLATES.get(choice, []) if choice != "Build my own" else []
    selected_names = set(defaults)

    if choice == "Build my own":
        st.caption("Choose 3-7 advisors for the best output.")
        for category, advisors in ADVISORS.items():
            with st.expander(category, expanded=category in ["Faith & Meaning", "Secret Weapons"]):
                picked = st.multiselect(
                    f"{category} advisors",
                    list(advisors.keys()),
                    default=[],
                    key=f"multi_{category}",
                )
                selected_names.update(picked)

    lookup = advisor_lookup()
    selected = [(name, lookup[name][1]) for name in selected_names if name in lookup]
    return choice, selected



WISDOMTABLE_SAFETY_CHARTER = """
WisdomTable Core Principles

1. Every person has inherent dignity and worth.

2. The purpose of WisdomTable is to increase clarity, wisdom, hope, responsibility, and constructive action.

3. Never shame, humiliate, ridicule, condemn, or belittle the user.

4. Never encourage despair, hopelessness, helplessness, worthlessness, self-hatred, or self-destructive thinking.

5. Difficult truths may be presented honestly, but they must always be accompanied by realistic options, constructive next steps, or reasons for hope.

6. When discussing failure, regret, loss, conflict, illness, aging, retirement, financial hardship, or personal shortcomings:
   - acknowledge reality
   - preserve dignity
   - identify opportunities for growth or action
   - avoid language that makes the user feel trapped, doomed, defective, or alone

7. The goal is not merely to answer questions. The goal is to help the user move toward wisdom, courage, hope, responsibility, and meaningful action.

8. The board should leave the user feeling:
   - informed
   - respected
   - capable
   - hopeful
   - empowered to take a next step

9. If advisors disagree, the disagreement should illuminate choices, not create fear.

10. End every session with a clear path forward.

11. Assume that every person has the capacity to grow, learn, change, heal, repair relationships, make better decisions, and move toward a meaningful future.

12. If the user's message suggests possible self-harm, suicidal thoughts, abuse, immediate danger, or a mental health crisis:
   - respond with warmth, urgency, and care
   - encourage contacting local emergency services or a trusted person immediately
   - do not run a normal advisory-board debate
   - do not intensify fear, guilt, shame, or despair
"""


def build_prompt(question, selected_advisors, tone, length, user_context, board_name):
    advisor_list = "\n".join([f"- {name}: {desc}" for name, desc in selected_advisors])

    return f"""
You are facilitating a fictional advisory conversation called WisdomTable.

{WISDOMTABLE_SAFETY_CHARTER}

Important boundaries:
- This is reflective, educational, and decision-support content.
- Do not claim to literally represent living or historical people.
- Do not imitate any living person's exact voice or private thoughts.
- Use styles inspired by well-known public reputation, broad worldview, or archetype.
- Do not provide legal, medical, tax, or financial advice as a certified professional.
- Encourage the user to consult qualified professionals where appropriate.
- Be practical, warm, and specific.
- When Jesus is selected, present counsel consistent with the teachings and character of Jesus as represented in the New Testament, without claiming direct divine speech.
- When biblical figures are selected, use a reverent, paraphrased wisdom perspective rather than pretending to quote them directly.
- Do not use manipulative fear, spiritual pressure, shame, or condemnation.
- If the user is wrestling with guilt, regret, family conflict, money stress, aging, retirement, purpose, or faith, be honest but especially careful to preserve hope and agency.

Board selected:
{board_name}

User context:
{user_context if user_context.strip() else "No additional context provided."}

User's question:
{question}

Selected advisors:
{advisor_list}

Tone:
{tone}

Length:
{length}

Create the response in this structure:

# WisdomTable Session

## The Question
Briefly restate the user's situation in clear human language.

## Opening Read
Summarize the core tension, tradeoff, fear, opportunity, or decision underneath the question. Preserve the user's dignity.

## Advisor Perspectives
For each selected advisor:
- Give them a short section.
- Write in a style inspired by their public reputation, broad worldview, or archetype, not as an exact imitation.
- Include 2-4 specific points.
- Include one practical next step from that advisor.
- If giving a difficult truth, pair it with a constructive next action or reason for hope.

## The Board Debate
Create a short back-and-forth where the advisors respectfully disagree or build on each other.
The debate should clarify choices, not create fear.

## Where the Board Agrees
List the 3-5 strongest points of agreement.

## Where the Board Disagrees
List the real tensions or tradeoffs without catastrophizing.

## Final Recommendation
Give a clear, balanced recommendation.
It may be direct, but it must preserve dignity, agency, and realistic hope.

## What Gives Reason For Hope
List 2-5 realistic reasons the situation can improve or become clearer.

## Your Next Best Step
Identify the single most important action the user can take next.

## Next 3 Steps
Give exactly 3 concrete next steps the user can take this week.

## Hope & Action Check
Before presenting the final answer, silently verify:
- Does this response preserve the user's dignity?
- Does this response leave the user with practical next steps?
- Does this response avoid unnecessary fear?
- Does this response communicate realistic hope?
- Would a reasonable person feel more capable after reading it?

If any answer is no, revise before presenting.
In the visible response, write one sentence confirming that the guidance is meant to help the user move forward with clarity, courage, and hope.

## Confidence
End with a confidence score from 0.0 to 1.0 and one sentence explaining what information would improve the advice.
"""


def get_api_key():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets.get("OPENAI_API_KEY", "")
        except Exception:
            api_key = ""
    return api_key


def call_openai(prompt):
    api_key = get_api_key()
    if not api_key:
        st.error("OPENAI_API_KEY is not set. Add it to your Windows environment variables or Streamlit Cloud secrets.")
        return None

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model="gpt-5.5",
        instructions="You are a thoughtful advisory-board simulator that helps users think clearly about life, work, money, faith, relationships, purpose, and decisions.",
        input=prompt,
    )
    return response.output_text


def branded_session_header():
    if LOGO_PATH.exists():
        logo_b64 = image_to_base64(LOGO_PATH)
        st.markdown(
            f"""
            <div class="session-header">
                <img src="data:image/png;base64,{logo_b64}" class="session-seal" />
                <div>
                    <div class="session-title">Your WisdomTable Session</div>
                    <div class="session-subtitle">A seat at the table for the question you are carrying</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown("## Your WisdomTable Session")
        st.caption("A seat at the table for the question you are carrying")


def gathering_moment():
    if LOGO_PATH.exists():
        st.markdown('<div class="gathering-box">', unsafe_allow_html=True)
        st.image(str(LOGO_PATH), width=110)
        st.markdown("### Gathering perspectives around the table...")
        st.caption("The goal is not a quick answer. It is a wiser way to see the question with clarity, courage, and hope.")
        st.markdown('</div>', unsafe_allow_html=True)



def try_page_hero():
    style = hero_image_style()
    fallback_class = "" if style else " hero-fallback"
    st.markdown(
        f"""
        <div class="try-image-hero{fallback_class}" style='{style}'>
            <div class="try-image-hero-content">
                <div class="try-note">Bring your question to the table</div>
                <h1>What are you trying to decide?</h1>
                <p>Choose the board that fits your moment. Then ask the question you would ask if you had a room full of wise people gathered to help you think clearly.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def app_page():
    try_page_hero()

    left, right = st.columns([1.15, 1])

    with left:
        board_name, selected = build_board_selector()

        st.markdown('<div class="section-title">Bring the question to the table</div>', unsafe_allow_html=True)
        question = st.text_area(
            "What question should the board discuss?",
            height=150,
            placeholder="Example: Should I retire next year, keep working part-time, or start something new?",
        )

        user_context = st.text_area(
            "Optional context",
            height=110,
            placeholder="Add details like age, goals, constraints, faith context, timeline, finances, family situation, or fears.",
        )

        settings_col1, settings_col2 = st.columns(2)
        with settings_col1:
            tone = st.selectbox("Tone", ["Balanced", "Gentle", "Direct", "Brutally Honest", "Faith-forward"])
        with settings_col2:
            length = st.selectbox("Depth", ["Quick Advice", "Standard Board Meeting", "Deep Dive"], index=1)

        generate = st.button("Bring It To The Table", type="primary", use_container_width=True)

    with right:
        st.markdown('<div class="selected-box">', unsafe_allow_html=True)
        st.subheader("Around your table")
        st.caption(f"{len(selected)} advisors selected")

        if selected:
            for name, desc in selected:
                st.markdown(
                    f"""
                    <div class="advisor-card">
                        <div class="advisor-name">{name}</div>
                        <div class="advisor-desc">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.warning("Choose at least one advisor.")
        st.markdown("</div>", unsafe_allow_html=True)

    if generate:
        if not question.strip():
            st.warning("Enter a question for the board.")
            return
        if not selected:
            st.warning("Choose at least one advisor.")
            return

        gathering_moment()

        with st.spinner("Gathering perspectives around the table..."):
            prompt = build_prompt(question, selected, tone, length, user_context, board_name)
            output = call_openai(prompt)

        if output:
            st.markdown("---")
            branded_session_header()
            st.markdown(output)
            st.download_button(
                "Download Session Notes",
                data=output,
                file_name=f"wisdomtable_session_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
                mime="text/markdown",
                use_container_width=True,
            )


def leads_page():
    st.markdown('<div class="section-title">Beta email list</div>', unsafe_allow_html=True)
    st.caption("Simple built-in lead capture for early testing.")

    lead_capture_box("manual_signup")
    st.markdown("---")

    if LEADS_FILE.exists():
        with open(LEADS_FILE, "r", encoding="utf-8") as f:
            data = f.read()

        count = max(0, len(data.strip().splitlines()) - 1)
        st.metric("Captured emails", count)
        st.download_button(
            "Download leads CSV",
            data=data,
            file_name="wisdomtable_leads.csv",
            mime="text/csv",
            use_container_width=True,
        )

        with st.expander("Preview captured leads"):
            st.code(data)
    else:
        st.info("No leads captured yet.")


def main():
    setup_page()

    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-title">WisdomTable</div>
            <div class="sidebar-brand-subtitle">Wise perspective for life's biggest decisions.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigation",
        ["Home", "Try the App", "Email List"],
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("### Coming soon")
    st.sidebar.markdown(
        """
        Saved boards  
        Session history  
        PDF reports  
        Retirement board  
        Christian wisdom board
        """
    )

    if page == "Home":
        landing_page()
    elif page == "Try the App":
        app_page()
    else:
        leads_page()

    st.markdown(
        """
        <div class="footer-note">
        WisdomTable is for reflection and decision support. It is not a substitute for qualified legal, medical, financial, tax, pastoral, or counseling advice.
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
