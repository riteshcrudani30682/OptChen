import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def visualize_trading_history():
    """
    Connects to the trading_history.db, fetches trade data,
    and generates a visualization of the trading performance.
    """
    db_path = 'trading_history.db'
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        
        # Read data from the trades table into a pandas DataFrame
        df = pd.read_sql_query("SELECT * FROM trades WHERE status = 'CLOSED'", conn)
        
        if df.empty:
            print("No closed trades found in the database to visualize.")
            return

        # Convert timestamp to datetime objects
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values(by='timestamp')
        
        # Calculate cumulative profit and loss
        df['cumulative_pnl'] = df['profit_loss'].cumsum()
        
        # --- Visualization ---
        sns.set_theme(style="darkgrid")
        fig, ax1 = plt.subplots(figsize=(12, 7))

        # Plot cumulative P&L
        ax1.plot(df['timestamp'], df['cumulative_pnl'], color='b', label='Cumulative P&L')
        ax1.set_xlabel('Timestamp')
        ax1.set_ylabel('Cumulative Profit & Loss (₹)', color='b')
        ax1.tick_params(axis='y', labelcolor='b')
        
        # Create a second y-axis for individual trade P&L
        ax2 = ax1.twinx()
        colors = ['g' if p > 0 else 'r' for p in df['profit_loss']]
        ax2.bar(df['timestamp'], df['profit_loss'], color=colors, alpha=0.6, width=0.01, label='Individual Trade P&L')
        ax2.set_ylabel('Individual Trade P&L (₹)', color='k')
        ax2.tick_params(axis='y', labelcolor='k')

        plt.title('Trading Performance Analysis')
        fig.tight_layout()
        plt.savefig('trading_performance.png')
        print("Generated trading performance chart: trading_performance.png")

        # --- Performance Summary ---
        total_trades = len(df)
        winning_trades = len(df[df['profit_loss'] > 0])
        losing_trades = len(df[df['profit_loss'] <= 0])
        win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
        total_pnl = df['profit_loss'].sum()
        
        print("\n--- Trading Performance Summary ---")
        print(f"Total Closed Trades: {total_trades}")
        print(f"Winning Trades:      {winning_trades}")
        print(f"Losing Trades:       {losing_trades}")
        print(f"Win Rate:            {win_rate:.2f}%")
        print(f"Total P&L:           ₹{total_pnl:.2f}")
        print("------------------------------------")

    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    visualize_trading_history()
