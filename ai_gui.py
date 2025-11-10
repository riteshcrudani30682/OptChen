import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
import time
import json
import sqlite3
from ai_paper_trading import PaperTradingBot


class AIPaperTradingUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Paper Trading - GUI")
        self.bot_thread = None
        self.bot = None

        # Top frame: controls
        ctrl = ttk.Frame(root, padding=10)
        ctrl.grid(row=0, column=0, sticky="ew")

        ttk.Label(ctrl, text="Symbol:").grid(row=0, column=0, sticky="w")
        self.symbol_var = tk.StringVar(value="NIFTY")
        self.symbol_combo = ttk.Combobox(ctrl, values=["NIFTY", "BANKNIFTY", "FINNIFTY"], width=12, textvariable=self.symbol_var)
        self.symbol_combo.grid(row=0, column=1, padx=6)

        ttk.Label(ctrl, text="Model:").grid(row=0, column=2, sticky="w")
        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(ctrl, values=[], width=30, textvariable=self.model_var)
        self.model_combo.grid(row=0, column=3, padx=6)

        ttk.Label(ctrl, text="Interval (s):").grid(row=0, column=4, sticky="w")
        self.interval_var = tk.StringVar(value="300")
        self.interval_entry = ttk.Entry(ctrl, width=8, textvariable=self.interval_var)
        self.interval_entry.grid(row=0, column=5, padx=6)

        self.start_btn = ttk.Button(ctrl, text="Start", command=self.start_bot)
        self.start_btn.grid(row=0, column=6, padx=6)
        self.stop_btn = ttk.Button(ctrl, text="Stop", command=self.stop_bot, state="disabled")
        self.stop_btn.grid(row=0, column=7)
        self.step_btn = ttk.Button(ctrl, text="Step", command=self.step_bot)
        self.step_btn.grid(row=0, column=8, padx=6)

        # Middle: status / dashboard
        dash = ttk.Frame(root, padding=(10, 0, 10, 10))
        dash.grid(row=1, column=0, sticky="nsew")
        root.rowconfigure(1, weight=1)
        root.columnconfigure(0, weight=1)

        self.market_text = scrolledtext.ScrolledText(dash, height=12)
        self.market_text.pack(fill="both", expand=True)

        # Bottom: trade history
        hist_frame = ttk.Frame(root, padding=(10, 0, 10, 10))
        hist_frame.grid(row=2, column=0, sticky="nsew")
        root.rowconfigure(2, weight=0)

        ttk.Label(hist_frame, text="Recent Trades:").pack(anchor="w")
        self.trades_text = scrolledtext.ScrolledText(hist_frame, height=8)
        self.trades_text.pack(fill="both", expand=True)
        self.refresh_trades_btn = ttk.Button(hist_frame, text="Refresh Trades", command=self.refresh_trades)
        self.refresh_trades_btn.pack(anchor="e", pady=(6,0))

        # initial load of trades
        self.refresh_trades()

        # Populate models
        self.populate_models()

    def populate_models(self):
        try:
            resp = requests.get("http://localhost:11434/api/tags", timeout=5)
            resp.raise_for_status()
            data = resp.json()
            models = sorted(set(m['name'] for m in data.get('models', [])))
            if models:
                self.model_combo['values'] = models
                self.model_var.set(models[0])
        except Exception as e:
            print("Could not fetch models:", e)

    def append_log(self, text):
        ts = time.strftime('%Y-%m-%d %H:%M:%S')
        self.market_text.insert(tk.END, f"[{ts}] {text}\n")
        self.market_text.see(tk.END)

    def update_dashboard(self, metrics, ai_signal, stats):
        # This is called from bot thread; marshal to main thread
        def _update():
            self.market_text.delete('1.0', tk.END)
            if metrics:
                self.market_text.insert(tk.END, f"Time: {metrics.get('timestamp')}\n")
                self.market_text.insert(tk.END, f"Spot Price: {metrics.get('spot_price')}\n")
                self.market_text.insert(tk.END, f"PCR (OI): {metrics.get('pcr_oi')}  |  PCR (Vol): {metrics.get('pcr_volume')}\n")
                self.market_text.insert(tk.END, f"Call OI Change: {metrics.get('call_oi_change')}\n")
                self.market_text.insert(tk.END, f"Put OI Change: {metrics.get('put_oi_change')}\n\n")

            if ai_signal:
                self.market_text.insert(tk.END, "AI ANALYSIS:\n")
                self.market_text.insert(tk.END, f"Sentiment: {ai_signal.get('sentiment')}\n")
                self.market_text.insert(tk.END, f"Signal: {ai_signal.get('signal')}\n")
                self.market_text.insert(tk.END, f"Risk Level: {ai_signal.get('risk')}\n")
                self.market_text.insert(tk.END, f"Reasoning: {ai_signal.get('reasoning')}\n\n")

            if stats:
                self.market_text.insert(tk.END, "PERFORMANCE:\n")
                self.market_text.insert(tk.END, f"Total Trades: {stats.get('total_trades')}\n")
                self.market_text.insert(tk.END, f"Win Rate: {stats.get('win_rate')}%\n")
                self.market_text.insert(tk.END, f"Total P&L: ₹{stats.get('total_pnl')}\n")

            self.market_text.see(tk.END)

        self.root.after(0, _update)

    def start_bot(self):
        model = self.model_var.get()
        symbol = self.symbol_var.get()
        try:
            interval = int(self.interval_var.get())
        except ValueError:
            messagebox.showerror("Invalid interval", "Interval must be an integer number of seconds")
            return

        self.bot = PaperTradingBot(symbol=symbol, model_name=model)
        # replace the bot's display method so we get updates in the GUI
        self.bot.display_dashboard = self.update_dashboard

        def _run():
            try:
                self.append_log(f"Starting bot for {symbol} using {model} (interval={interval}s)")
                self.bot.run(interval=interval)
            except Exception as e:
                self.append_log(f"Bot error: {e}")
            finally:
                self.append_log("Bot stopped")
                # update UI buttons on main thread
                self.root.after(0, lambda: (self.start_btn.config(state="normal"), self.stop_btn.config(state="disabled")))

        self.bot_thread = threading.Thread(target=_run, daemon=True)
        self.bot_thread.start()
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        # disable step while continuous run is active
        self.step_btn.config(state="disabled")

    def stop_bot(self):
        if self.bot:
            self.append_log("Stopping bot...")
            self.bot.stop()
            # bot.run will exit; thread will finish
            self.stop_btn.config(state="disabled")
            self.start_btn.config(state="normal")
            # re-enable step after stopping
            self.step_btn.config(state="normal")

    def step_bot(self):
        """Run a single iteration (run_once) in a background thread."""
        model = self.model_var.get()
        symbol = self.symbol_var.get()

        def _step():
            try:
                # If there's already a long-running bot, prefer using it
                if self.bot is None:
                    self.append_log(f"Creating temporary bot for single step: {symbol} ({model})")
                    temp_bot = PaperTradingBot(symbol=symbol, model_name=model)
                    temp_bot.display_dashboard = self.update_dashboard
                    metrics, ai_signal, stats = temp_bot.run_once()
                else:
                    self.append_log("Running single step on existing bot")
                    metrics, ai_signal, stats = self.bot.run_once()

                if metrics:
                    self.append_log(f"Step complete - Spot: {metrics.get('spot_price')} Signal: {ai_signal.get('signal') if ai_signal else 'N/A'}")
                else:
                    self.append_log("Step did not return metrics (fetch failed)")
            except Exception as e:
                self.append_log(f"Step error: {e}")

        threading.Thread(target=_step, daemon=True).start()

    def refresh_trades(self):
        try:
            conn = sqlite3.connect('trading_history.db')
            cur = conn.cursor()
            cur.execute('''SELECT id, timestamp, signal, entry_price, status, profit_loss FROM trades ORDER BY id DESC LIMIT 50''')
            rows = cur.fetchall()
            conn.close()

            self.trades_text.delete('1.0', tk.END)
            if not rows:
                self.trades_text.insert(tk.END, 'No trades recorded yet.\n')
                return

            for r in rows:
                line = f"#{r[0]} {r[1]} | {r[2]} @ {r[3]} | status={r[4]} pnl={r[5]}\n"
                self.trades_text.insert(tk.END, line)
            self.trades_text.see(tk.END)
        except Exception as e:
            self.append_log(f"Failed to load trades: {e}")


if __name__ == '__main__':
    root = tk.Tk()
    app = AIPaperTradingUI(root)
    root.mainloop()
