Cyber Ethics Simulator — AI in Aotearoa Cloud Security

Author: Alex Abraham Paramanandam
Course: AIML430 – Capstone Project
Institution: Te Herenga Waka – Victoria University of Wellington


Overview

The Cyber Ethics Simulator is a hybrid capstone project exploring the ethical implications of AI-assisted cybersecurity in an Aotearoa (New Zealand) context.
It demonstrates how automated decisions in cloud security can be influenced by cultural and ethical principles — particularly Tikanga Māori values of kaitiakitanga (guardianship), manaakitanga (care), and whanaungatanga (relationships).

Built with Python 3.12 + Streamlit, the simulator allows users to explore ethical trade-offs between technical performance, fairness, sovereignty, and operations.

Live App: 🔗 https://cyberethicssimulator-9zbcshd4ms5tv337ry5tez.streamlit.app/

⚙️ Features

🧩 Interactive scenario selection

🎚️ Adjustable model sensitivity and Māori ethics sliders

📊 Real-time KPI visualisation across four dimensions

📜 Automatic audit log (runs_log.csv)

📈 Insights dashboard aggregating historical results

💡 Educational design supporting NZ AI-ethics policy and Māori data sovereignty principles

🏗️ Project Structure
Cyber_Ethics_Simulator/
│
├── app.py                # Main Streamlit interface
├── policy_engine.py       # Core ethical weighting logic
├── scenarios.json         # Input scenarios (editable)
├── requirements.txt       # Dependencies
└── README.md              # Project description

🚀 Local Setup
1️⃣ Clone the Repository
git clone https://github.com/paramaalex/Cyber_Ethics_Simulator.git
cd Cyber_Ethics_Simulator

2️⃣ Install Dependencies
pip install -r requirements.txt

3️⃣ Run the App
streamlit run app.py

4️⃣ Open in Browser

Streamlit will automatically launch at
👉 http://localhost:8501

💡 Simulator Controls
Control	Description
Scenario	Choose a cyber-incident scenario
Model Sensitivity	Adjusts aggressiveness of AI decision
Ethics Weightings	Māori principles that shift ethical scoring
Decision Options	Auto-lockdown / Human Review / Monitor & Log / Notify Partner
Insights Tab	Shows historical performance metrics
📘 Aotearoa Context

The project supports the Digital Strategy for Aotearoa 2030 and aligns with Māori data-ethics frameworks (Te Ara Tika, Te Mana Raraunga).
It demonstrates how responsible AI can integrate cultural stewardship, transparency, and fairness into security automation.

🧠 Learning Outcomes

Applied ethical-AI principles to a cybersecurity use case.

Integrated Māori cultural frameworks into model parameters.

Designed an explainable and educational Streamlit simulator.

Practised responsible AI communication suitable for policy audiences.

📄 License

This project is provided for academic and educational use under a non-commercial license.
© 2025 Alex Abraham Paramanandam.
