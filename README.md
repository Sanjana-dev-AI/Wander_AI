
# ✈️ WanderAI – AI-Powered Smart Travel Agent

<img src="assets/wander-demo.gif" alt="WanderAI Demo" width="100%">


<p align="center">
  <b>Your Personal AI Travel Companion 🌍</b><br>
  Discover. Explore. Experience.
</p>

WanderAI is an intelligent AI-powered travel assistant designed to make travel planning easier, smarter, and more personalized. It helps users discover destinations, plan trips, explore attractions, estimate budgets, and get travel recommendations using AI and web search.

Built with **Python, Streamlit, Agno, Groq AI, and DuckDuckGo**.

---

## 🌟 Features

- 🤖 **AI Travel Assistant** – Intelligent travel recommendations.
- 🌍 **Destination Explorer** – Discover popular destinations.
- 🧭 **Smart Trip Planner** – Generate personalized itineraries.
- 💰 **Budget Planning** – Estimate travel expenses.
- 🏨 **Hotel Recommendations** – Explore accommodation suggestions.
- 🔎 **Web Search Integration** – Research using DuckDuckGo.
- 💬 **Interactive Chat Interface** – Chat with your AI travel agent.
- 🎨 **Modern UI Design** – Glassmorphism and gradient effects.
- 🌈 **Animated Background** – Automatic travel image slideshow.
- 📱 **Responsive Design** – Mobile, tablet, laptop, and desktop support.
- ✨ **Interactive Effects** – Hover animations, glowing buttons, and 3D flip cards.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Frontend and web application |
| Agno | AI agent framework |
| Groq API | LLM inference |
| Qwen 3.8 27B | AI model |
| DuckDuckGo | Web search integration |
| Python-dotenv | Environment variable management |

---

## 📁 Project Structure

```text
WanderAI/
│
├── ui.py
├── agent.py
├── .env
├── requirements.txt
├── README.md
│
└── assets/
    ├── logo.png
    └── background.png
```


## 🎨 UI Highlights

- Modern glassmorphism interface.
- Animated gradient backgrounds.
- Automatic travel photo slideshow.
- Rainbow gradient typography.
- 3D flip cards.
- Interactive sidebar navigation.
- Glowing hover effects.
- Responsive layouts.

---

## 🚀 Future Enhancements

- [ ] Live flight search and price comparison.
- [ ] Real-time hotel availability.
- [ ] Interactive maps integration.
- [ ] Weather forecasts.
- [ ] Currency conversion.
- [ ] PDF itinerary downloads.
- [ ] User authentication.
- [ ] Save and manage travel plans.
- [ ] Multi-language AI support.
- [ ] Travel booking integrations.

---

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Groq API authentication key |

## 🚀 Deploy to Render

1. Create a Render Blueprint from this repository; Render will use `render.yaml` to build and run the Streamlit app.
2. Set `GROQ_API_KEY` in the Render service's environment variables.
3. Disable automatic deploys in the Render service to avoid duplicate deployments. Create a deploy hook in the service settings and add its URL to the GitHub repository as the Actions secret `RENDER_DEPLOY_HOOK_URL` (Settings → Secrets and variables → Actions).

After setup, pushes to `main` deploy automatically after the Python syntax check passes. Pull requests do not deploy. You can also deploy manually from the GitHub Actions workflow on `main`.

---

## ⚠️ Disclaimer

WanderAI provides AI-generated travel suggestions and estimated information. Flight prices, hotel availability, bookings, and travel requirements should be independently verified before making travel arrangements.

---

## 👩‍💻 Author

**Sanjana Chauhan**

AI & Software Development Enthusiast

---

## ⭐ Support

If you like this project, consider giving it a ⭐ on GitHub!

**WanderAI – Explore More, Worry Less! ✈️🌍**