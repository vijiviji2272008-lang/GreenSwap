# GreenSwap — Sustainable Product Exchange & Food Sharing

Streamlit + MySQL application for listing reusable products, sharing surplus food, managing requests and recording completed exchanges.

## Requirements
- Python 3.10+
- MySQL 8+
- Windows 10/11 or macOS/Linux

## Setup (Windows)
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
Create a database and tables by running `database.sql` in MySQL Workbench. Copy `.env.example` to `.env` and set your local MySQL credentials.

```powershell
streamlit run main.py
```

Register an account, then optionally grant admin role using MySQL:
```sql
USE greenswap;
UPDATE users SET role='admin' WHERE email='your-email@example.com';
```
Log out and back in to refresh the role.

## Notes
- Never commit `.env`, passwords or API keys.
- Local uploads are excluded from Git. For cloud deployment, configure persistent object storage.
- Impact metrics are counts of recorded actions, not verified environmental measurements.
- Food sharing users must communicate allergens, safe handling and collection details.
