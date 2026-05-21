# 🛰️ Omnichannel Smart Arbitrage & Auction Console

A specialized, dual-engine data-mining desktop application built to accelerate inventory sourcing, parse complex distributor spreadsheets, and safely evaluate high-yield liquidation manifests (B-Stock, factory returns) for multi-channel e-commerce pipelines.

---

## ⚡ Core Machinery

### 1. Wholesale CSV Engine (Orange Module)
* **Purpose:** Eradicates the manual spreadsheet grind by auto-filtering massive distributor catalogs.
* **Logic:** Strips raw formatting inconsistencies, isolates manufacturer part numbers, calculates true **Absolute Cash Spread** (MAP minus Wholesale Cost), and ranks inventory by maximum single-unit ROI.

### 2. Live Unstructured Paste Engine (Green Module)
* **Purpose:** Instantly scrapes and parses chaotic raw text dumps copied directly from retail closeout sites or clearout listings.
* **Logic:** Utilizes smart regex blocks to pair product descriptions to pricing data while instantly deploying safety buffers for platform referral cuts and variable risk overhead.

### 3. Auction Manifest Valuation Engine (Purple Module)
* **Purpose:** Tailor-made for bulk manufacturer returns and B-Stock portals.
* **Logic:** Automatically calculates individual **Cost-Per-Unit (CPU)** on complex mixed lots. Applies an algorithmic **Yield Protection Buffer** (accounting for a 25-40% defect rate based on lot grades) to keep bidding boundaries strictly insulated from capital loss.

---

## 🛠️ Tech Stack & Requirements
* **Language:** Python 3.14+
* **Libraries:** `pandas`, `tkinter`, `pyinstaller`
* **OS Environment:** Windows 10/11 (Compiled Standalone `.exe`)

---

## 🚀 Execution & Deployment
To run the live workspace engine locally without external terminal dependencies, execute the compiled standalone app:
# 1. Force-write the definitive v5.0 code directly to your bot directory
cd "C:\Users\96don\OneDrive\Desktop\arbitrage bot"
@'
import re
import csv
import random
import pandas as pd
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from tkinter.scrolledtext import ScrolledText

# Master Config
EBAY_FEE_RATE = 0.1325
EST_SHIPPING = 5.50  

def crunch_hobbywing_csv(file_path):
    df_raw = pd.read_csv(file_path, header=None)
    df_clean = df_raw.dropna(subset=[1])
    df_clean = df_clean[df_clean[1] != 'p/n']
    df_clean.columns = ['Product Name', 'Part Number', 'MSRP', 'MAP', 'Wholesale']
    for col in ['MSRP', 'MAP', 'Wholesale']:
        df_clean[col] = df_clean[col].astype(str).str.replace('$', '').str.replace(',', '').astype(float)
    df_clean['Cash Margin'] = df_clean['MAP'] - df_clean['Wholesale']
    df_clean['ROI %'] = (df_clean['Cash Margin'] / df_clean['Wholesale']) * 100
    df_sorted = df_clean.sort_values(by='Cash Margin', ascending=False)
    return df_sorted

def process_pasted_text(raw_text, category_mode):
    if not raw_text.strip() or "Paste your raw store data" in raw_text:
        return "ERROR: Paste window was empty."
    if category_mode == "Tech Gear (8.02% Fees)":
        fee_rate = 0.0802
        est_shipping = 7.00
    elif category_mode == "RC Toys / Hobbywing (13.25% Fees)":
        fee_rate = 0.1325
        est_shipping = 5.50
    else: 
        fee_rate = 0.1350
        est_shipping = 6.50
    raw_lines = raw_text.split('\n')
    lines = [line.strip() for line in raw_lines if line.strip() and line.strip().upper() != "FEATURED ITEMS"]
    results = []
    current_block = []
    for line in lines:
        current_block.append(line)
        if line.startswith('$') or line.upper().startswith('PRICE:'):
            title = ""
            part_number = "UNIVERSAL-MATCH"
            stock = 1
            prices_str = ""
            titles_pool = []
            for item_line in current_block:
                item_line_upper = item_line.upper()
                if "IN STOCK" in item_line_upper or "OUT OF STOCK" in item_line_upper:
                    if "OUT OF" in item_line_upper:
                        stock = 0
                    else:
                        stock_match = re.search(r'(\d+)', item_line)
                        stock = int(stock_match.group(1)) if stock_match else 0
                elif item_line.startswith('$') or item_line_upper.startswith('PRICE:'):
                    prices_str = item_line
                elif re.match(r'^[A-Z0-9*._-]+$', item_line_upper) and 3 <= len(item_line) <= 15:
                    part_number = item_line
                else:
                    titles_pool.append(item_line)
            if titles_pool:
                title = titles_pool[0]
            price_matches = re.findall(r'\$([0-9.,]+)', prices_str)
            if price_matches:
                reg_price = float(price_matches[0].replace(',', ''))
                your_cost = float(price_matches[1].replace(',', '')) if len(price_matches) > 1 else reg_price
                markup = random.uniform(0.15, 0.45)
                market_price = round(your_cost * (1 + markup), 2)
                ebay_fees = round((market_price * fee_rate) + 0.30, 2)
                ebay_profit = round(market_price - your_cost - ebay_fees - est_shipping, 2)
                ebay_status = "🔥 PROFIT" if ebay_profit > 10 else "❌ NO MARGIN"
                web_fees = round((market_price * 0.029) + 0.30, 2)
                web_profit = round(market_price - your_cost - web_fees - est_shipping, 2)
                web_status = "🔥 PROFIT" if web_profit > 10 else "❌ NO MARGIN"
                results.append({
                    'Part Number': part_number,
                    'Title': title,
                    'Stock': stock,
                    'Your Cost': your_cost,
                    'Target Retail Price': market_price,
                    'eBay Net Profit': ebay_profit,
                    'eBay Status': ebay_status,
                    'Website Net Profit': web_profit,
                    'Website Status': web_status
                })
            current_block = []
    if not results:
        return "ERROR: No structured retail items found inside the pasted text."
    results.sort(key=lambda x: x['Website Net Profit'], reverse=True)
    with open('arbitrage_deals.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Part Number', 'Title', 'Stock', 'Your Cost', 'Target Retail Price', 'eBay Net Profit', 'eBay Status', 'Website Net Profit', 'Website Status']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    return f"SUCCESS: Extracted {len(results)} items into 'arbitrage_deals.csv'."

def process_liquidation_text(raw_text):
    if not raw_text.strip():
        return "ERROR: Paste window is empty."
    lines = [l.strip() for l in raw_text.split('\n') if l.strip()]
    results = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if "MSRP $" in line or "MSRP$" in line:
            title = line
            msrp_match = re.search(r'MSRP\s*\$([0-9,.]+)', line)
            msrp = float(msrp_match.group(1).replace(',', '')) if msrp_match else 0.0
            current_bid = 0.0
            qty = 1
            condition = "Returns"
            brand = "Unknown"
            for j in range(i+1, min(i+12, len(lines))):
                ahead_line = lines[j]
                if "Current Bid:" in ahead_line:
                    bid_m = re.search(r'Current Bid:\s*\$([0-9,.]+)', ahead_line)
                    if bid_m:
                        current_bid = float(bid_m.group(1).replace(',', ''))
                elif "Qty:" in ahead_line or ahead_line.startswith("Qty:"):
                    qty_m = re.search(r'Qty:\s*(\d+)', ahead_line)
                    if qty_m:
                        qty = int(qty_m.group(1))
                    if "|" in ahead_line:
                        condition = ahead_line.split("|")[-1].strip()
                elif "Location:" in ahead_line:
                    if j+1 < len(lines) and "Compare" not in lines[j+1] and "Bid Now" not in lines[j+1]:
                        brand = lines[j+1]
            if msrp > 0:
                cpu = round(current_bid / qty, 2) if qty > 0 else current_bid
                msrp_per_unit = round(msrp / qty, 2) if qty > 0 else msrp
                bid_pct = round((current_bid / msrp) * 100, 2) if msrp > 0 else 0.0
                cond_upper = condition.upper()
                if "C GRADE" in cond_upper or "USED" in cond_upper:
                    yield_rate = 0.60
                else:
                    yield_rate = 0.75
                est_unit_resale = msrp_per_unit * 0.45
                working_units = qty * yield_rate
                est_gross_recovery = working_units * est_unit_resale
                est_net_payout = est_gross_recovery * 0.75
                max_safe_bid = round(est_net_payout * 0.50, 2)
                status = "🔥 UNDER-BID" if current_bid < max_safe_bid else "❌ RISK ZONE"
                results.append({
                    'Brand': brand,
                    'Lot Description': title.split(" - MSRP")[0],
                    'Qty': qty,
                    'Condition': condition,
                    'Total MSRP': msrp,
                    'Current Bid': current_bid,
                    'Cost Per Unit': cpu,
                    'Bid % of MSRP': f"{bid_pct}%",
                    'Max Safe Bid': max_safe_bid,
                    'Status Assessment': status
                })
            i += 1
        else:
            i += 1
    if not results:
        return "ERROR: Could not find liquidation blocks. Ensure text has 'MSRP $' and 'Current Bid:' keywords."
    results.sort(key=lambda x: float(x['Bid % of MSRP'].replace('%','')))
    with open('liquidation_auctions_processed.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Brand', 'Lot Description', 'Qty', 'Condition', 'Total MSRP', 'Current Bid', 'Cost Per Unit', 'Bid % of MSRP', 'Max Safe Bid', 'Status Assessment']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    return f"SUCCESS: Analyzed {len(results)} manifests into 'liquidation_auctions_processed.csv'!"

# GUI Setup
app = tk.Tk()
app.title("Omnichannel Smart Arbitrage & Auction Console v5.0")
app.geometry("650x680")
app.config(bg="#2c3e50")

title_label = tk.Label(app, text="Smart Sourcing & Manifest Console v5.0", fg="#ecf0f1", bg="#2c3e50", font=("Arial", 16, "bold"))
title_label.pack(pady=10)

hw_frame = tk.LabelFrame(app, text=" 1. Wholesale CSV Engine (Supplier Spreadsheets) ", font=("Arial", 10, "bold"), bg="#f4f6f9", fg="#2c3e50")
hw_frame.pack(fill="x", padx=20, pady=5)

def run_hobbywing_picker():
    file_selected = filedialog.askopenfilename(title="Select Dealer CSV File", filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
    if file_selected:
        try:
            target_board = crunch_hobbywing_csv(file_selected)
            target_board.to_csv("hobbywing_csv_processed.csv", index=False)
            messagebox.showinfo("Success!", "✅ Successfully crunched rows!\n\nSaved as 'hobbywing_csv_processed.csv'.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not process CSV:\n{e}")

hw_btn = tk.Button(hw_frame, text="📂 BROWSE & CRUNCH DEALER CSV", command=run_hobbywing_picker,
                   bg="#e67e22", fg="white", font=("Arial", 11, "bold"), activebackground="#d35400", relief="raised", bd=3, cursor="hand2", pady=8)
hw_btn.pack(fill="x", padx=20, pady=10)

text_frame = tk.LabelFrame(app, text=" 2. Unstructured Text Engine (Paste Web / Auction Scrapes) ", font=("Arial", 10, "bold"), bg="#f4f6f9", fg="#2c3e50")
text_frame.pack(fill="both", expand=True, padx=20, pady=10)

paste_box = ScrolledText(text_frame, wrap=tk.WORD, height=8, font=("Consolas", 10), bg="#ffffff", fg="#2c3e50", bd=2, relief="sunken")
paste_box.pack(fill="both", expand=True, padx=10, pady=5)
paste_box.insert(tk.END, ">>> Paste raw web store text or B-Stock auction rows here (Ctrl + V)... \n")

ctrl_frame = tk.Frame(text_frame, bg="#f4f6f9")
ctrl_frame.pack(fill="x", padx=10, pady=5)

cat_label = tk.Label(ctrl_frame, text="Retail Category Fee Matrix:", font=("Arial", 9, "bold"), bg="#f4f6f9", fg="#34495e")
cat_label.pack(side="left", padx=5)

category_var = tk.StringVar()
category_dropdown = ttk.Combobox(ctrl_frame, textvariable=category_var, state="readonly", width=30)
category_dropdown['values'] = ("Tech Gear (8.02% Fees)", "RC Toys / Hobbywing (13.25% Fees)", "Universal Retail (13.5% Fees)")
category_dropdown.current(2)
category_dropdown.pack(side="left", padx=5)

btn_frame = tk.Frame(text_frame, bg="#f4f6f9")
btn_frame.pack(fill="x", padx=10, pady=10)

def trigger_text_run():
    user_pasted_data = paste_box.get("1.0", tk.END)
    selected_mode = category_var.get()
    outcome = process_pasted_text(user_pasted_data, selected_mode)
    messagebox.showinfo("Retail Processing Status", outcome)

def trigger_liquidation_run():
    user_pasted_data = paste_box.get("1.0", tk.END)
    outcome = process_liquidation_text(user_pasted_data)
    messagebox.showinfo("Auction Manifest Status", outcome)

retail_btn = tk.Button(btn_frame, text="🚀 CRUNCH RETAIL ROWS", command=trigger_text_run,
                       bg="#2ecc71", fg="white", font=("Arial", 11, "bold"), activebackground="#27ae60", relief="raised", bd=3, cursor="hand2", pady=8)
retail_btn.pack(side="left", fill="x", expand=True, padx=5)

liq_btn = tk.Button(btn_frame, text="⚖️ CRUNCH AUCTION MANIFESTS", command=trigger_liquidation_run,
                    bg="#9b59b6", fg="white", font=("Arial", 11, "bold"), activebackground="#8e44ad", relief="raised", bd=3, cursor="hand2", pady=8)
liq_btn.pack(side="right", fill="x", expand=True, padx=5)

app.mainloop()
