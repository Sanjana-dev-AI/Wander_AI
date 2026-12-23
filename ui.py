
import streamlit as st
import sqlite3
import re
import json
from datetime import datetime
from pathlib import Path
from textwrap import dedent
import streamlit.components.v1 as components
from dotenv import load_dotenv

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools

# ---------------- CONFIG ----------------

load_dotenv()

st.set_page_config(
    page_title="WanderAI | Smart Travel Agent",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        -45deg,
        #080c27,
        #17113d,
        #102e46,
        #251044
    );
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    color: white;
}

@keyframes gradientBG {
    0% {background-position: 0% 50%;}
    50% {background-position: 100% 50%;}
    100% {background-position: 0% 50%;}
}

/* Hide default Streamlit header */
header[data-testid="stHeader"] {
    background: transparent;
}

/* Main heading */
.hero-title {
    font-size: 55px;
    font-weight: 900;
    text-align: center;
    background: linear-gradient(
        90deg,
        #00dbde,
        #fc00ff,
        #ffcc70,
        #00dbde
    );
    background-size: 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: rainbow 5s linear infinite;
}

@keyframes rainbow {
    0% {background-position: 0%;}
    100% {background-position: 300%;}
}

.subtitle {
    text-align: center;
    color: #c6d3ff;
    font-size: 18px;
    margin-bottom: 35px;
}

/* Glass cards */
.glass-card {
    background: rgba(255,255,255,0.08);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 22px;
    padding: 25px;
    transition: all 0.4s ease;
    box-shadow: 0 8px 32px rgba(0,0,0,0.25);
}

.glass-card:hover {
    transform: translateY(-10px) scale(1.02);
    border-color: #00e5ff;
    box-shadow: 0 0 25px rgba(0,229,255,0.35);
}

/* About page */
.about-wrap {
    max-width: 1120px;
    margin: 0 auto 35px;
}

.about-hero {
    position: relative;
    overflow: hidden;
    min-height: 270px;
    padding: 48px 52px;
    background:
        linear-gradient(110deg, rgba(7,14,45,.96), rgba(38,22,86,.72)),
        url("https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1600&q=85");
    background-size: cover;
    background-position: center;
}

.about-hero::after {
    content: "";
    position: absolute;
    width: 260px;
    height: 260px;
    right: -90px;
    bottom: -145px;
    border: 1px solid rgba(100,244,255,.5);
    border-radius: 50%;
    box-shadow: 0 0 70px rgba(100,244,255,.22);
}

.about-kicker {
    color: #64f4ff;
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.18em;
    text-transform: uppercase;
}

.about-hero h2 {
    max-width: 720px;
    margin: 12px 0 14px;
    font-size: clamp(2.1rem, 4.6vw, 3.5rem);
    line-height: 1.02;
    background: linear-gradient(90deg, #ffffff, #83f7ff, #d6b6ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.about-hero p {
    max-width: 690px;
    margin: 0;
    color: #edf3ff;
    line-height: 1.7;
}

.about-grid {
    display: grid;
    grid-template-columns: repeat(12, minmax(0, 1fr));
    gap: 18px;
    margin-top: 20px;
}

.about-panel {
    position: relative;
    overflow: hidden;
    background: linear-gradient(145deg, rgba(255,255,255,.11), rgba(255,255,255,.055));
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 22px;
    padding: 30px;
    box-shadow: 0 16px 45px rgba(0,0,0,0.28);
    transition: transform .24s ease, border-color .24s ease, box-shadow .24s ease;
}

.about-panel::before {
    content: "";
    position: absolute;
    width: 190px;
    height: 190px;
    top: -125px;
    right: -80px;
    border-radius: 50%;
    background: rgba(100,244,255,.12);
    filter: blur(5px);
    pointer-events: none;
}

.about-panel:hover {
    transform: translateY(-4px);
    border-color: rgba(100,244,255,.42);
    box-shadow: 0 20px 50px rgba(0,0,0,.32), 0 0 24px rgba(100,244,255,.08);
}

.about-story {
    grid-column: span 5;
}

.about-features {
    grid-column: span 7;
}

.about-eyebrow {
    margin-bottom: 10px;
    color: #8ceef5;
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: .15em;
    text-transform: uppercase;
}

.about-panel-icon {
    display: grid;
    width: 48px;
    height: 48px;
    margin-bottom: 20px;
    place-items: center;
    border: 1px solid rgba(100,244,255,.3);
    border-radius: 15px;
    background: rgba(0,229,255,.1);
    font-size: 1.35rem;
}

.about-panel h3 {
    margin: 0 0 10px;
    color: #ffffff;
    font-size: 1.35rem;
    line-height: 1.25;
}

.about-panel p {
    margin: 0;
    color: #dbe5ff;
    line-height: 1.75;
}

.about-note {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 24px;
    padding-top: 18px;
    border-top: 1px solid rgba(255,255,255,.12);
    color: #eafaff;
    font-size: .9rem;
}

.about-note span {
    color: #64f4ff;
    font-weight: 800;
}

.feature-list {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 11px;
    list-style: none;
    padding: 0;
    margin: 14px 0 0;
}

.feature-list li {
    display: flex;
    align-items: flex-start;
    gap: 11px;
    min-height: 76px;
    padding: 14px;
    border-radius: 15px;
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.11);
    transition: transform .2s ease, background .2s ease, border-color .2s ease;
}

.feature-list li:hover {
    transform: translateY(-3px);
    background: rgba(100,244,255,.08);
    border-color: rgba(100,244,255,.4);
}

.feature-icon {
    flex: 0 0 auto;
    font-size: 1.15rem;
}

.feature-copy {
    display: grid;
    gap: 4px;
}

.feature-copy strong {
    color: #f5f8ff;
    font-size: .91rem;
}

.feature-copy small {
    color: #c3d0eb;
    font-size: .78rem;
    line-height: 1.45;
}

.about-tech {
    grid-column: 1 / -1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    padding-top: 22px;
    padding-bottom: 22px;
}

.about-tech h3 {
    margin-bottom: 0;
}

.tech-pills {
    display: flex;
    justify-content: flex-end;
    flex-wrap: wrap;
    gap: 9px;
    margin-top: 0;
}

.tech-pills span {
    padding: 8px 13px;
    border-radius: 999px;
    background: rgba(0,229,255,0.12);
    border: 1px solid rgba(100,244,255,0.35);
    color: #dffcff;
    font-size: 0.86rem;
    transition: background .2s ease, transform .2s ease;
}

.tech-pills span:hover {
    transform: translateY(-2px);
    background: rgba(0,229,255,.2);
}

@media (max-width: 768px) {
    .about-grid {
        grid-template-columns: 1fr;
    }

    .about-story,
    .about-features,
    .about-tech {
        grid-column: 1;
    }

    .feature-list {
        grid-template-columns: 1fr;
    }

    .about-tech {
        display: block;
    }

    .tech-pills {
        justify-content: flex-start;
        margin-top: 16px;
    }

    .about-hero {
        min-height: 0;
        padding: 34px 22px;
    }

    .about-panel {
        padding: 20px;
    }
}

/* Flip cards */
.flip-card {
    background: transparent;
    width: 100%;
    height: 190px;
    perspective: 1000px;
}

.flip-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transition: transform 0.8s;
    transform-style: preserve-3d;
}

.flip-card:hover .flip-inner {
    transform: rotateY(180deg);
}

.flip-front, .flip-back {
    position: absolute;
    width: 100%;
    height: 100%;
    border-radius: 20px;
    padding: 25px;
    backface-visibility: hidden;
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(255,255,255,0.2);
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
}

.flip-back {
    transform: rotateY(180deg);
    background: linear-gradient(135deg,#6a11cb,#2575fc);
}

/* Rainbow border */
.rainbow-card {
    padding: 3px;
    border-radius: 20px;
    background: linear-gradient(
        90deg,
        #ff0080,
        #7928ca,
        #007cf0,
        #00dfd8,
        #ff0080
    );
    background-size: 300%;
    animation: rainbowBorder 5s linear infinite;
}

@keyframes rainbowBorder {
    to {background-position: 300%;}
}

.rainbow-content {
    background: rgba(10,15,40,0.95);
    border-radius: 18px;
    padding: 20px;
    height: 100%;
}

/* Buttons */
.stButton > button {
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.3);
    background: linear-gradient(90deg,#7b2ff7,#00c6ff);
    color: white;
    font-weight: bold;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    transform: scale(1.06);
    box-shadow: 0 0 20px #00c6ff;
    border-color: white;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: rgba(255,255,255,0.08);
    color: white;
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.2);
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.08);
    backdrop-filter: blur(15px);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px;
    margin-bottom: 12px;
    transition: 0.3s ease;
}

[data-testid="stChatMessage"]:hover {
    border-color: #00e5ff;
    transform: translateX(4px);
}

/* Floating animation */
.float {
    animation: floating 3s ease-in-out infinite;
}

@keyframes floating {
    0%,100% {transform: translateY(0);}
    50% {transform: translateY(-12px);}
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(8,12,39,0.85);
    border-right: 1px solid rgba(255,255,255,0.12);
}

/* Footer */
.footer {
    text-align: center;
    color: #aab5d5;
    padding: 25px;
    font-size: 13px;
}

/* ---------- FULL-SCREEN TRAVEL PHOTO SLIDESHOW ---------- */
.stApp {
    background: transparent !important;
}

.bg-slideshow {
    position: fixed;
    inset: 0;
    z-index: 0;
    overflow: hidden;
    pointer-events: none;
}

.bg-slideshow .slide {
    position: absolute;
    inset: 0;
    background-size: cover;
    background-position: center;
    opacity: 0;
    transform: scale(1.04);
    animation: travelPhotoCycle 32s infinite;
    will-change: opacity, transform;
}

/* Slow, cross-fading cycle: each photo stays visible for about 8 seconds */
.bg-slideshow .slide:nth-child(1) {
    background-image: url("https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=2000&q=85");
    animation-delay: 0s;
}
.bg-slideshow .slide:nth-child(2) {
    background-image: url("https://images.unsplash.com/photo-1516483638261-f4dbaf036963?w=2000&q=85");
    animation-delay: 8s;
}
.bg-slideshow .slide:nth-child(3) {
    background-image: url("https://images.unsplash.com/photo-1501785888041-af3ef285b470?w=2000&q=85");
    animation-delay: 16s;
}
.bg-slideshow .slide:nth-child(4) {
    background-image: url("https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=2000&q=85");
    animation-delay: 24s;
}

@keyframes travelPhotoCycle {
    0%   { opacity: 0; transform: scale(1.04); }
    2%   { opacity: 1; }
    22%  { opacity: 1; transform: scale(1); }
    25%  { opacity: 0; }
    100% { opacity: 0; transform: scale(1); }
}

/* Dark transparent layer keeps text readable over photos */
.bg-slideshow::after {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(
        120deg,
        rgba(5, 10, 30, 0.82),
        rgba(10, 12, 40, 0.58),
        rgba(5, 20, 38, 0.78)
    );
}

/* Keep Streamlit content above the slideshow */
.stApp [data-testid="stAppViewContainer"] {
    position: relative;
    z-index: 1;
    background: transparent !important;
}

section[data-testid="stSidebar"] {
    position: relative;
    z-index: 3;
    background: rgba(5, 10, 32, 0.82) !important;
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
}

/* ---------- HIGHLIGHT THE SIDEBAR >> / << CONTROL ---------- */
button[data-testid="stSidebarCollapseButton"],
button[data-testid="stSidebarExpandButton"],
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarExpandButton"] button,
[data-testid="stSidebarCollapsedControl"] button {
    width: 44px !important;
    height: 44px !important;
    min-width: 44px !important;
    border-radius: 14px !important;
    color: #ffffff !important;
    background: linear-gradient(135deg, #ff3cac, #784ba0, #2b86c5) !important;
    border: 1px solid rgba(255,255,255,0.75) !important;
    box-shadow:
        0 0 10px rgba(0, 229, 255, 0.85),
        0 0 24px rgba(255, 0, 170, 0.55) !important;
    transition: transform 0.25s ease, box-shadow 0.25s ease !important;
    animation: sidebarArrowPulse 1.8s ease-in-out infinite;
}

button[data-testid="stSidebarCollapseButton"]:hover,
button[data-testid="stSidebarExpandButton"]:hover,
[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stSidebarExpandButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover {
    transform: scale(1.16) !important;
    box-shadow:
        0 0 14px #00e5ff,
        0 0 30px #ff00c8,
        0 0 44px rgba(0, 229, 255, 0.7) !important;
}

button[data-testid="stSidebarCollapseButton"] svg,
button[data-testid="stSidebarExpandButton"] svg,
[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stSidebarExpandButton"] svg,
[data-testid="stSidebarCollapsedControl"] svg {
    color: white !important;
    fill: white !important;
    stroke: white !important;
    width: 22px !important;
    height: 22px !important;
}

@keyframes sidebarArrowPulse {
    0%, 100% {
        filter: brightness(1);
        box-shadow: 0 0 8px rgba(0,229,255,0.65);
    }
    50% {
        filter: brightness(1.35);
        box-shadow: 0 0 18px #00e5ff, 0 0 28px rgba(255,0,200,0.7);
    }
}

/* Respect reduced-motion accessibility preference */
@media (prefers-reduced-motion: reduce) {
    .bg-slideshow .slide,
    button[data-testid="stSidebarCollapseButton"],
    button[data-testid="stSidebarExpandButton"] {
        animation: none !important;
    }
}

/* =========================================================
   RESPONSIVE LAYOUT — MOBILE / TABLET / LAPTOP / LARGE SCREEN
   ========================================================= */

/* App frame and content width */
html, body, [data-testid="stAppViewContainer"], .stApp {
    min-width: 320px;
    width: 100%;
}

[data-testid="stMainBlockContainer"] {
    width: 100%;
    max-width: 1580px;
    padding-left: clamp(1rem, 3vw, 3.25rem) !important;
    padding-right: clamp(1rem, 3vw, 3.25rem) !important;
    padding-top: clamp(1rem, 2.5vw, 2.5rem) !important;
    margin-left: auto !important;
    margin-right: auto !important;
}

/* Give desktop sidebar a consistent width */
section[data-testid="stSidebar"] {
    min-width: 275px;
    max-width: 320px;
}

/* Main content should remain above the animated background */
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {
    position: relative;
    z-index: 2;
}

/* Larger, balanced hero area on wide displays */
.hero-title {
    font-size: clamp(2.4rem, 5vw, 4.8rem) !important;
    line-height: 1.08;
    overflow-wrap: anywhere;
}

.subtitle {
    font-size: clamp(1rem, 1.5vw, 1.3rem) !important;
    padding-left: 1rem;
    padding-right: 1rem;
}

/* Keep cards and columns from overflowing */
.glass-card,
.rainbow-card,
.flip-card {
    width: 100%;
    min-width: 0;
    box-sizing: border-box;
}

.stMarkdown, .stText, p, li {
    overflow-wrap: break-word;
}

/* Inputs and buttons should use available width */
.stTextInput, .stTextArea, .stSelectbox,
.stNumberInput, .stButton {
    width: 100%;
    max-width: 100%;
}

.stButton > button {
    min-height: 2.8rem;
    white-space: normal;
}

/* Tablet */
@media (max-width: 992px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: 1.25rem !important;
        padding-right: 1.25rem !important;
    }

    section[data-testid="stSidebar"] {
        min-width: 250px;
        max-width: 280px;
    }

    .flip-card {
        height: 175px;
    }

    .glass-card {
        padding: 20px;
    }
}

/* Mobile phones */
@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding: 1rem 0.85rem 2rem !important;
        width: 100% !important;
        max-width: 100% !important;
    }

    [data-testid="stMain"] {
        width: 100% !important;
        min-width: 0 !important;
    }

    [data-testid="stAppViewContainer"] {
        width: 100% !important;
        max-width: 100vw !important;
    }

    section[data-testid="stSidebar"][data-collapsed="true"] {
        display: none !important;
        width: 0 !important;
        min-width: 0 !important;
        max-width: 0 !important;
        flex: 0 0 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        transform: none !important;
    }

    section[data-testid="stSidebar"][data-collapsed="false"] {
        position: fixed !important;
        inset: 0 auto 0 0 !important;
        height: 100vh !important;
        width: min(85vw, 290px) !important;
        min-width: min(85vw, 290px) !important;
        max-width: min(85vw, 290px) !important;
        z-index: 999 !important;
        box-shadow: 18px 0 45px rgba(0,0,0,.55);
    }

    [data-testid="stMain"] [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: column !important;
        gap: 0.75rem !important;
        width: 100% !important;
    }

    [data-testid="stMain"] [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }

    [data-testid="stMain"] [data-testid="stColumn"] > div {
        width: 100% !important;
    }

    [data-testid="stAppViewContainer"] > .main,
    [data-testid="stAppViewContainer"] > div,
    [data-testid="stAppViewContainer"] > section + div {
        min-width: 0 !important;
    }

    [data-testid="stAppViewContainer"] [data-testid="stMain"] {
        width: 100vw !important;
        max-width: 100vw !important;
        flex: 1 1 100vw !important;
        margin-left: 0 !important;
    }

    [data-testid="stMain"] [data-testid="stDataFrame"],
    [data-testid="stMain"] [data-testid="stTable"],
    [data-testid="stMain"] table {
        display: block;
        width: 100% !important;
        max-width: 100%;
        overflow-x: auto;
    }

    [data-testid="stChatInput"] {
        width: calc(100vw - 1.7rem) !important;
        max-width: calc(100vw - 1.7rem) !important;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        min-width: 0;
        overflow-wrap: anywhere;
    }

    .hero-title {
        font-size: clamp(2rem, 10vw, 3.2rem) !important;
        margin-top: 0.5rem;
    }

    .subtitle {
        font-size: 0.98rem !important;
        margin-bottom: 1.4rem;
    }

    .glass-card {
        padding: 17px;
        border-radius: 17px;
    }

    .flip-card {
        height: 165px;
        margin-bottom: 0.75rem;
    }

    .flip-front, .flip-back {
        padding: 14px;
        border-radius: 16px;
    }

    .flip-front h1 {
        font-size: 2rem;
        margin: 0;
    }

    .flip-front h3, .flip-back h3 {
        font-size: 1rem;
    }

    .flip-front p, .flip-back p {
        font-size: 0.82rem;
    }

    .rainbow-content {
        padding: 16px;
    }

    [data-testid="stChatMessage"] {
        padding: 0.65rem;
    }

    /* Keep sidebar usable on narrow screens */
    section[data-testid="stSidebar"] {
        min-width: min(85vw, 290px);
        max-width: min(85vw, 290px);
    }

    /* Slightly smaller but easy-to-tap sidebar toggle */
    button[aria-label="Expand sidebar"],
    button[aria-label="Collapse sidebar"] {
        display: inline-flex !important;
        width: 44px !important;
        height: 44px !important;
        min-width: 44px !important;
        align-items: center !important;
        justify-content: center !important;
        z-index: 1001 !important;
        color: #fff !important;
        background: linear-gradient(135deg, #ff3cac, #784ba0, #2b86c5) !important;
        border: 1px solid rgba(255,255,255,.75) !important;
        border-radius: 14px !important;
        box-shadow: 0 0 14px rgba(0,229,255,.65) !important;
    }

    button[aria-label="Expand sidebar"] {
        position: fixed !important;
        left: 8px !important;
        top: 8px !important;
    }

    button[data-testid="stSidebarCollapseButton"],
    button[data-testid="stSidebarExpandButton"],
    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="stSidebarExpandButton"] button,
    [data-testid="stSidebarCollapsedControl"] button {
        width: 40px !important;
        height: 40px !important;
        min-width: 40px !important;
    }

    .footer {
        padding: 18px 8px;
        font-size: 0.75rem;
    }
}

/* Very small phones */
@media (max-width: 420px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
    }

    [data-testid="stChatInput"] {
        width: calc(100vw - 1.3rem) !important;
        max-width: calc(100vw - 1.3rem) !important;
    }

    .hero-title {
        font-size: 2rem !important;
    }

    .glass-card h2 {
        font-size: 1.2rem;
    }

    .glass-card p {
        font-size: 0.88rem;
    }
}

/* Large desktop / wide monitor */
@media (min-width: 1500px) {
    [data-testid="stMainBlockContainer"] {
        max-width: 1720px;
        padding-left: 3.5rem !important;
        padding-right: 3.5rem !important;
    }

    .glass-card {
        padding: 32px;
        border-radius: 26px;
    }

    .flip-card {
        height: 220px;
    }
}

/* Avoid horizontal scrolling at every breakpoint */
* {
    box-sizing: border-box;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    overflow-x: clip;
}

</style>
""", unsafe_allow_html=True)


# Background slideshow: four travel photos in a slow, cross-fading cycle
st.markdown("""
<div class="bg-slideshow" aria-hidden="true">
    <div class="slide"></div>
    <div class="slide"></div>
    <div class="slide"></div>
    <div class="slide"></div>
</div>
""", unsafe_allow_html=True)


# ---------------- AGENT ----------------

@st.cache_resource
def build_agent():
    return Agent(
        model=Groq(id="qwen/qwen3.8-27b"),
        markdown=True,
        instructions="""
        You are WanderAI, a helpful and expert travel agent.

        Help users with:
        - Travel destinations
        - Hotels and accommodation
        - Flight and train information
        - Trip planning
        - Travel budgets
        - Food and local attractions
        - International travel tips

        Give structured, accurate and friendly responses.
        Clearly mention when information needs verification.
        Use Markdown headings, bullets, tables, and emphasis when they improve clarity.
        Include a relevant Markdown image when a destination or place would benefit from one,
        using a direct public image URL, for example:
        ![Place description](https://images.unsplash.com/photo-id?w=1200&q=85)
        For a useful visual comparison or trend, use a fenced ```vega-lite block containing
        a valid Vega-Lite JSON specification. For diagrams, use fenced ```mermaid or
        fenced ```dot blocks. Use rich visuals only when they genuinely help answer.
        """,
        add_datetime_to_context=True,
        tools=[DuckDuckGoTools()],
    )


# ---------------- SESSION STATE ----------------

DB_PATH = Path(__file__).resolve().parent / "wanderai_history.db"


def init_history_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
        """)


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def create_conversation(title="New conversation"):
    timestamp = now_iso()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO conversations (title, created_at, updated_at) VALUES (?, ?, ?)",
            (title, timestamp, timestamp),
        )
        return cursor.lastrowid


def list_conversations():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(
            "SELECT id, title, updated_at FROM conversations ORDER BY updated_at DESC"
        ).fetchall()


def load_messages(conversation_id):
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT role, content FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        ).fetchall()
    return [{"role": role, "content": content} for role, content in rows]


def save_message(conversation_id, role, content):
    timestamp = now_iso()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO messages (conversation_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (conversation_id, role, content, timestamp),
        )
        conn.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (timestamp, conversation_id),
        )


def update_conversation_title(conversation_id, title):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
            (title, now_iso(), conversation_id),
        )


def delete_conversation(conversation_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
        conn.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))


def clear_conversation(conversation_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))


def render_rich_message(content):
    parts = re.split(r"```([a-zA-Z0-9_-]*)\n(.*?)```", content, flags=re.DOTALL)
    for index in range(0, len(parts), 3):
        markdown_text = parts[index]
        if markdown_text.strip():
            st.markdown(markdown_text)

        if index + 2 >= len(parts):
            continue

        language = (parts[index + 1] or "").strip().lower()
        code = parts[index + 2].strip()
        if not code:
            continue

        if language == "mermaid":
            escaped = json.dumps(code)
            components.html(
                f"""
                <div id="diagram" style="background:white;border-radius:12px;padding:12px;overflow:auto;"></div>
                <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
                <script>
                  mermaid.initialize({{ startOnLoad: false, theme: "default" }});
                  mermaid.render("graph", {escaped}).then(function(result) {{
                    document.getElementById("diagram").innerHTML = result.svg;
                  }}).catch(function(error) {{
                    document.getElementById("diagram").innerText = error.message;
                  }});
                </script>
                """,
                height=420,
            )
        elif language in ("dot", "graphviz"):
            try:
                st.graphviz_chart(code)
            except Exception as exc:
                st.error(f"Could not render graph: {exc}")
        elif language in ("vega-lite", "vega"):
            try:
                st.vega_lite_chart(None, json.loads(code), use_container_width=True)
            except Exception as exc:
                st.error(f"Could not render chart: {exc}")
        else:
            st.code(code, language=language or None)


def render_flower_loading(height=760, placeholder=None):
    """Render slow full-height flower rain and double flowers on click."""
    rain_html = f"""
    <style>
      html, body {{ margin:0; width:100%; height:{height}px; overflow:hidden; background:transparent; }}
      #flower-rain {{
        position:absolute; inset:0; overflow:hidden;
        background:linear-gradient(180deg, rgba(8,12,39,.03), rgba(8,12,39,.34));
      }}
      .rain-flower {{
        position:absolute; top:-90px; user-select:none; cursor:pointer;
        filter:drop-shadow(0 5px 5px rgba(0,0,0,.35));
        animation:flower-rain var(--duration) linear infinite;
        animation-delay:var(--delay);
      }}
      @keyframes flower-rain {{
        0% {{ transform:translateY(-90px) translateX(0) rotate(0deg); opacity:0; }}
        7% {{ opacity:1; }}
        50% {{ transform:translateY({height//2}px) translateX(var(--sway)) rotate(180deg); }}
        100% {{ transform:translateY({height + 120}px) translateX(0) rotate(360deg); opacity:.18; }}
      }}
      #flower-label {{
        position:absolute; left:50%; top:18px; transform:translateX(-50%);
        z-index:2; color:white; background:rgba(8,12,39,.78);
        border:1px solid rgba(255,255,255,.18); padding:8px 14px;
        border-radius:999px; font-family:sans-serif; font-size:13px; white-space:nowrap;
      }}
    </style>
    <div id="flower-rain">
      <div id="flower-label">Loading... click a flower to double it 🌸</div>
    </div>
    <script>
      const rain = document.getElementById("flower-rain");
      const flowers = ["🌸", "🌺", "🌹", "🌻", "🪷", "🌼"];
      function makeFlower(index) {{
        const flower = document.createElement("div");
        flower.className = "rain-flower";
        flower.textContent = flowers[index % flowers.length];
        flower.style.left = (2 + ((index * 37) % 96)) + "%";
        flower.style.fontSize = (24 + (index % 5) * 4) + "px";
        flower.style.setProperty("--duration", (9 + (index % 7) * .8) + "s");
        flower.style.setProperty("--delay", -(index % 18) * .8 + "s");
        flower.style.setProperty("--sway", ((index * 29) % 100 - 50) + "px");
        rain.appendChild(flower);
      }}
      for (let i = 0; i < 65; i++) makeFlower(i);
      rain.addEventListener("click", (event) => {{
        const clicked = event.target.closest(".rain-flower");
        if (!clicked) return;
        const flowersInRain = [...rain.querySelectorAll(".rain-flower")];
        flowersInRain.forEach(item => item.remove());
        for (let i = 0; i < flowersInRain.length * 2; i++) makeFlower(i);
      }});
    </script>
    """
    if placeholder is not None:
        with placeholder.container():
            components.html(rain_html, height=height)
        return
    components.html(rain_html, height=height)


init_history_db()

if "active_conversation_id" not in st.session_state:
    conversations = list_conversations()
    if conversations:
        st.session_state.active_conversation_id = conversations[0][0]
    else:
        st.session_state.active_conversation_id = create_conversation()

if "messages" not in st.session_state:
    st.session_state.messages = load_messages(st.session_state.active_conversation_id)

if "agent" not in st.session_state:
    st.session_state.agent = build_agent()


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("## ✈️ WanderAI")

    st.markdown("---")

    st.markdown("### 🌍 Explore")

    page = st.radio(
        "Navigation",
        [
            "🏠 Home",
            "💬 AI Travel Chat",
            "🧭 Trip Planner",
            "🌎 Destinations",
            "ℹ️ About"
        ]
    )

    if page == "💬 AI Travel Chat":
        st.markdown("### 💬 Chats")
        if st.button("＋ New chat", use_container_width=True):
            st.session_state.active_conversation_id = create_conversation()
            st.session_state.messages = []
            st.rerun()

        with st.expander("Chat history", expanded=True):
            for conversation_id, title, _ in list_conversations()[:15]:
                button_label = title if len(title) <= 34 else title[:31] + "..."
                chat_col, menu_col = st.columns([4, 1])
                with chat_col:
                    if st.button(
                        button_label,
                        key=f"conversation_{conversation_id}",
                        use_container_width=True,
                    ):
                        st.session_state.active_conversation_id = conversation_id
                        st.session_state.messages = load_messages(conversation_id)
                        st.rerun()
                with menu_col:
                    if hasattr(st, "popover"):
                        with st.popover("⋯", help="Chat options"):
                            rename_value = st.text_input(
                                "Rename",
                                value=title,
                                key=f"rename_{conversation_id}",
                            )
                            if st.button(
                                "Save",
                                key=f"rename_save_{conversation_id}",
                                use_container_width=True,
                            ):
                                new_title = rename_value.strip()
                                if new_title:
                                    update_conversation_title(conversation_id, new_title)
                                    st.rerun()
                            if st.button(
                                "Delete",
                                key=f"delete_{conversation_id}",
                                use_container_width=True,
                            ):
                                delete_conversation(conversation_id)
                                remaining = list_conversations()
                                if conversation_id == st.session_state.active_conversation_id:
                                    if remaining:
                                        st.session_state.active_conversation_id = remaining[0][0]
                                        st.session_state.messages = load_messages(remaining[0][0])
                                    else:
                                        st.session_state.active_conversation_id = create_conversation()
                                        st.session_state.messages = []
                                st.rerun()
                    else:
                        if st.button("⋯", key=f"menu_{conversation_id}", help="Chat options"):
                            st.session_state[f"menu_open_{conversation_id}"] = not st.session_state.get(
                                f"menu_open_{conversation_id}", False
                            )
                            st.rerun()
                        if st.session_state.get(f"menu_open_{conversation_id}", False):
                            rename_value = st.text_input(
                                "Rename",
                                value=title,
                                key=f"rename_{conversation_id}",
                            )
                            if st.button("Save", key=f"rename_save_{conversation_id}"):
                                new_title = rename_value.strip()
                                if new_title:
                                    update_conversation_title(conversation_id, new_title)
                                    st.rerun()
                            if st.button("Delete", key=f"delete_{conversation_id}"):
                                delete_conversation(conversation_id)
                                remaining = list_conversations()
                                if conversation_id == st.session_state.active_conversation_id:
                                    if remaining:
                                        st.session_state.active_conversation_id = remaining[0][0]
                                        st.session_state.messages = load_messages(remaining[0][0])
                                    else:
                                        st.session_state.active_conversation_id = create_conversation()
                                        st.session_state.messages = []
                                st.rerun()

    st.markdown("---")

    st.markdown("### ⚙️ Preferences")

    travel_style = st.selectbox(
        "Travel Style",
        ["Adventure", "Luxury", "Budget", "Family", "Solo"]
    )

    currency = st.selectbox(
        "Currency",
        ["INR ₹", "USD $", "EUR €"]
    )

    if st.button("🗑️ Clear Active Chat", use_container_width=True):
        clear_conversation(st.session_state.active_conversation_id)
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.caption("Powered by Agno + Groq AI")


# ---------------- HOME PAGE ----------------

if page == "🏠 Home":

    st.markdown(
        '<div class="hero-title">WanderAI ✈️</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Your Personal AI Travel Companion 🌍'
        '<br>Discover. Explore. Experience.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="glass-card">
        <h2 style="text-align:center;">
            🚀 Explore the World with AI
        </h2>
        <p style="text-align:center;color:#d0dcff;">
            Plan your dream vacation with intelligent AI assistance.
            Discover beautiful destinations, create itineraries
            and explore the world smarter.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="flip-card">
          <div class="flip-inner">
            <div class="flip-front">
              <h1>🏝️</h1>
              <h3>Destinations</h3>
              <p>Hover to explore</p>
            </div>
            <div class="flip-back">
              <h3>Discover Places</h3>
              <p>Find your next dream destination.</p>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="flip-card">
          <div class="flip-inner">
            <div class="flip-front">
              <h1>🤖</h1>
              <h3>AI Assistant</h3>
              <p>Hover to explore</p>
            </div>
            <div class="flip-back">
              <h3>Smart AI</h3>
              <p>Get personalized travel suggestions.</p>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="flip-card">
          <div class="flip-inner">
            <div class="flip-front">
              <h1>🗺️</h1>
              <h3>Trip Planner</h3>
              <p>Hover to explore</p>
            </div>
            <div class="flip-back">
              <h3>Plan Trips</h3>
              <p>Create your personalized itinerary.</p>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("## ✨ Why Choose WanderAI?")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div class="rainbow-card">
          <div class="rainbow-content">
            <h3>🌈 Smart Recommendations</h3>
            <p>AI-powered travel recommendations and research.</p>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="rainbow-card">
          <div class="rainbow-content">
            <h3>💎 Beautiful Experiences</h3>
            <p>Explore new destinations and build memorable trips.</p>
          </div>
        </div>
        """, unsafe_allow_html=True)


# ---------------- AI CHAT PAGE ----------------

elif page == "💬 AI Travel Chat":

    st.markdown("## 🤖 AI Travel Assistant")
    st.caption("Ask anything about your next journey.")

    # Display previous messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            render_rich_message(message["content"])

    # Chat input
    prompt = st.chat_input(
        "🌍 Where would you like to travel?"
    )

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        save_message(st.session_state.active_conversation_id, "user", prompt)
        if len(st.session_state.messages) == 1:
            title = prompt.strip().replace("\n", " ")
            update_conversation_title(
                st.session_state.active_conversation_id,
                title[:45] + ("..." if len(title) > 45 else ""),
            )

        with st.chat_message("user"):
            render_rich_message(prompt)

        with st.chat_message("assistant"):
            loading_placeholder = st.empty()
            render_flower_loading(height=760, placeholder=loading_placeholder)

            try:
                response = st.session_state.agent.run(prompt)
                answer = response.content
            except Exception as e:
                loading_placeholder.empty()
                st.error(f"Error: {str(e)}")
            else:
                loading_placeholder.empty()
                render_rich_message(answer)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })
                save_message(
                    st.session_state.active_conversation_id,
                    "assistant",
                    answer,
                )


# ---------------- TRIP PLANNER ----------------

elif page == "🧭 Trip Planner":

    st.markdown("## 🧭 Smart Trip Planner")

    st.markdown("""
    <div class="glass-card">
    Plan your next adventure using AI.
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        source = st.text_input("📍 Starting Location")
        destination = st.text_input("🌍 Destination")
        days = st.number_input(
            "📅 Number of Days",
            min_value=1,
            max_value=60,
            value=5
        )

    with col2:
        budget = st.number_input(
            "💰 Total Budget (INR)",
            min_value=1000,
            value=20000,
            step=1000
        )

        people = st.number_input(
            "👥 Number of Travellers",
            min_value=1,
            max_value=50,
            value=2
        )

        style = st.selectbox(
            "🎒 Travel Preference",
            ["Budget", "Adventure", "Luxury", "Relaxation", "Family"]
        )

    if st.button("✨ Generate My Travel Plan", use_container_width=True):

        if not source or not destination:
            st.warning("Please enter starting point and destination.")

        else:

            query = f"""
            Create a detailed {days}-day travel itinerary.

            Starting location: {source}
            Destination: {destination}
            Budget: ₹{budget}
            Travellers: {people}
            Travel style: {style}

            Include:
            1. Day-wise itinerary
            2. Tourist attractions
            3. Food recommendations
            4. Accommodation suggestions
            5. Estimated expenses
            6. Travel tips
            """

            with st.spinner("🌍 Creating your dream trip..."):

                try:
                    response = st.session_state.agent.run(query)

                    st.markdown(
                        '<div class="rainbow-card"><div class="rainbow-content">',
                        unsafe_allow_html=True
                    )

                    st.markdown(response.content)

                    st.markdown(
                        '</div></div>',
                        unsafe_allow_html=True
                    )

                except Exception as e:
                    st.error(str(e))


# ---------------- DESTINATIONS ----------------

elif page == "🌎 Destinations":

    st.markdown("## 🌎 Popular Travel Destinations")

    destinations = [
        ("🏔️", "Switzerland", "Mountains and beautiful landscapes"),
        ("🏝️", "Maldives", "Beaches and crystal-clear water"),
        ("🕌", "Dubai", "Luxury shopping and architecture"),
        ("🗻", "Japan", "Culture, technology and nature"),
        ("🏰", "Paris", "Romance and beautiful architecture"),
        ("🌿", "Kerala", "Nature and peaceful backwaters")
    ]

    cols = st.columns(3)

    for i, (emoji, name, description) in enumerate(destinations):

        with cols[i % 3]:

            st.markdown(f"""
            <div class="glass-card" style="margin-bottom:20px;">
                <h1 style="text-align:center;">{emoji}</h1>
                <h3 style="text-align:center;">{name}</h3>
                <p style="text-align:center;color:#cbd5ff;">
                    {description}
                </p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                f"Explore {name}",
                key=f"explore_{name}",
                use_container_width=True
            ):
                st.session_state.selected_destination = name
                st.session_state.messages.append({
                    "role": "user",
                    "content": f"Plan a trip to {name}."
                })
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Open AI Travel Chat and ask me about {name}!"
                })
                st.rerun()


# ---------------- ABOUT ----------------

# ---------------- POWERFUL ABOUT PAGE ----------------

elif page == "ℹ️ About":

    st.markdown("""
    <style>
    .about-hero-new {
        padding: 55px 35px;
        border-radius: 25px;
        text-align: center;
        background: linear-gradient(
            120deg,
            rgba(15, 25, 65, .95),
            rgba(75, 30, 120, .85),
            rgba(0, 120, 150, .8)
        );
        border: 1px solid rgba(255,255,255,.25);
        box-shadow: 0 15px 45px rgba(0,0,0,.3);
    }

    .about-hero-new h1 {
        font-size: clamp(35px, 5vw, 65px);
        font-weight: 900;
        background: linear-gradient(
            90deg, #00eaff, #ff75df, #ffffff
        );
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .about-hero-new p {
        color: #e0eaff;
        font-size: 18px;
        line-height: 1.8;
    }

    .about-card-new {
        padding: 25px;
        min-height: 190px;
        border-radius: 20px;
        background: rgba(255,255,255,.09);
        border: 1px solid rgba(255,255,255,.2);
        transition: .35s ease;
        margin-bottom: 15px;
    }

    .about-card-new:hover {
        transform: translateY(-8px);
        border-color: #00eaff;
        box-shadow: 0 0 25px rgba(0,234,255,.25);
    }

    .about-card-new h3 {
        color: #8df5ff;
    }

    .about-card-new p {
        color: #d9e5ff;
        line-height: 1.7;
    }

    .tech-pill {
        display: inline-block;
        padding: 11px 19px;
        margin: 7px;
        border-radius: 30px;
        color: white;
        background: linear-gradient(120deg,#6028a8,#087fae);
        border: 1px solid rgba(255,255,255,.3);
        transition: .3s;
    }

    .tech-pill:hover {
        transform: translateY(-5px);
        box-shadow: 0 0 15px #00eaff;
    }

    .about-section-heading {
        color: white;
        font-size: 29px;
        font-weight: 800;
        margin-top: 35px;
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

    # HERO SECTION
    st.markdown("""
    <div class="about-hero-new">
        <div style="font-size:55px;">✈️ 🌍</div>
        <h1>Discover the World with WanderAI</h1>
        <p>
            Your intelligent AI-powered travel companion.
            Explore destinations, discover experiences,
            and create personalized travel journeys.
        </p>
        <p>
            ✨ Discover More • Explore More • Travel Smarter
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # PROJECT OVERVIEW
    st.markdown(
        '<div class="about-section-heading">🌟 About Our Project</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    WanderAI is an AI-powered smart travel assistant designed
    to simplify the way people discover and plan their journeys.

    It combines artificial intelligence, web search and
    interactive interfaces to help users explore destinations,
    generate travel itineraries and understand travel options.

    Whether you are planning a solo adventure, a family vacation
    or a relaxing getaway, WanderAI helps you organize your ideas
    into a structured travel plan.
    """)

    st.write("")

    # PROJECT METRICS
    st.markdown(
        '<div class="about-section-heading">📊 Project Overview</div>',
        unsafe_allow_html=True
    )

    m1, m2, m3, m4 = st.columns(4)

    with m1:
        st.metric("AI Assistant", "Active", "Groq + Agno")

    with m2:
        st.metric("Navigation", "5", "Application Pages")

    with m3:
        st.metric("Chat History", "SQLite", "Local Database")

    with m4:
        st.metric("Web Search", "Enabled", "DuckDuckGo")

    # MISSION AND VISION
    st.markdown(
        '<div class="about-section-heading">🎯 Our Mission & Vision</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div class="about-card-new">
            <h3>🎯 Our Mission</h3>
            <p>
                To make travel planning easier, smarter and
                more accessible through AI-powered assistance
                and personalized recommendations.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="about-card-new">
            <h3>🚀 Our Vision</h3>
            <p>
                To create a smarter travel experience where
                technology helps people discover new places
                and plan meaningful journeys.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # FEATURES
    st.markdown(
        '<div class="about-section-heading">💎 Powerful Features</div>',
        unsafe_allow_html=True
    )

    features = [
        ("🤖", "AI Travel Assistant",
         "Ask travel questions and receive AI-generated guidance."),

        ("🧭", "Smart Trip Planner",
         "Generate day-wise itineraries using destination, budget and preferences."),

        ("🌎", "Destination Explorer",
         "Discover popular destinations and explore travel ideas."),

        ("🔎", "Web Search Integration",
         "Use DuckDuckGo tools to research travel-related information."),

        ("💬", "Conversation History",
         "Save, revisit, rename and delete conversations using SQLite."),

        ("💰", "Budget Planning",
         "Include budget and traveller information when generating trip plans."),

        ("🎨", "Interactive UI",
         "Explore animated backgrounds, glass cards and responsive layouts."),

        ("🌍", "Travel Preferences",
         "Choose travel styles and preferred currencies.")
    ]

    cols = st.columns(2)

    for i, (icon, title, description) in enumerate(features):

        with cols[i % 2]:
            st.markdown(f"""
            <div class="about-card-new">
                <h2>{icon}</h2>
                <h3>{title}</h3>
                <p>{description}</p>
            </div>
            """, unsafe_allow_html=True)

    # HOW IT WORKS
    st.markdown(
        '<div class="about-section-heading">⚙️ How WanderAI Works</div>',
        unsafe_allow_html=True
    )

    steps = [
        ("01", "User Input", "Enter your travel questions or trip details."),
        ("02", "AI Processing", "Agno connects your request with the Groq model."),
        ("03", "Research", "DuckDuckGo tools support web-based research."),
        ("04", "AI Response", "The assistant generates a structured response."),
        ("05", "Save History", "Conversation messages are stored in SQLite.")
    ]

    for number, title, description in steps:
        with st.container(border=True):
            c1, c2 = st.columns([1, 8])

            with c1:
                st.markdown(f"## 🔹 {number}")

            with c2:
                st.markdown(f"### {title}")
                st.write(description)

    # TECHNOLOGY STACK
    st.markdown(
        '<div class="about-section-heading">💻 Technology Stack</div>',
        unsafe_allow_html=True
    )

    technologies = [
        "Python", "Streamlit", "Agno",
        "Groq AI", "DuckDuckGo",
        "SQLite", "HTML5", "CSS3"
    ]

    st.markdown(
        "".join(
            f'<span class="tech-pill">{tech}</span>'
            for tech in technologies
        ),
        unsafe_allow_html=True
    )

    # WHY WANDER AI
    st.markdown(
        '<div class="about-section-heading">💜 Why Choose WanderAI?</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):
        st.markdown("""
        - AI-powered travel assistance.
        - Personalized trip planning inputs.
        - Interactive and responsive interface.
        - Organized conversation history.
        - Destination discovery and research.
        - Budget-conscious itinerary generation.
        """)

    st.info(
        "WanderAI provides AI-generated travel guidance. "
        "Always verify current prices, bookings, schedules "
        "and travel requirements with official providers."
    )

    # FINAL CTA
    st.markdown("""
    <div class="about-hero-new">
        <h1>Ready for Your Next Adventure?</h1>
        <p>
            Your next journey begins with an idea.
            Let WanderAI help you explore it.
        </p>
        <div style="font-size:35px;">🌍 ✈️ 🏔️ 🏝️</div>
    </div>
    """, unsafe_allow_html=True)


