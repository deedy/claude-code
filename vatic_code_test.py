#!/usr/bin/env python
"""
VATIC LABS Trade Pairing Analysis

This program analyzes price quotes and trades to identify paired trades and their profitability.
It processes quotes and trades files to match opening and closing trades in FIFO order.

Author: Coding Exercise Submission
Python Version: Tested with Python 3.x (compatible with 2.7+ with minor modifications)

ASSUMPTIONS:
1. If a line is corrupted (wrong number of fields or invalid data), it is skipped with a warning to stderr
2. If a trade references a symbol with no quote data, we skip that trade
3. Times are assumed to be non-negative integers
4. Prices and quantities are assumed to be positive numbers

ERROR HANDLING:
- Invalid lines are logged to stderr and skipped
- Missing quote data for a symbol results in trade being skipped
- Invalid numeric conversions are caught and logged

ALGORITHM:
1. Parse quotes file and build a quote history per symbol
2. For each trade:
   - Look up prevailing bid/ask at trade time
   - Determine liquidity tag (Passive/Aggressive)
   - Update inventory using FIFO queue
   - Generate paired trade records when closing trades
3. Output all paired trades to stdout
"""

import sys
from collections import deque, defaultdict
from decimal import Decimal, ROUND_HALF_UP


class QuoteTracker:
    """Tracks bid/ask quotes for symbols over time."""

    def __init__(self):
        # Map from symbol to list of (time, bid, ask) tuples
        self.quotes = defaultdict(list)

    def add_quote(self, time, symbol, bid, ask):
        """Add a quote update for a symbol."""
        self.quotes[symbol].append((time, bid, ask))

    def get_quote_at_time(self, symbol, time):
        """Get the prevailing bid/ask for a symbol at a given time.

        Returns (bid, ask) or None if no quote exists.
        """
        if symbol not in self.quotes:
            return None

        # Find the most recent quote at or before the given time
        quotes_list = self.quotes[symbol]

        # Binary search would be more efficient, but for clarity using linear search
        # Since quotes are added in time order, we can iterate backwards
        result = None
        for q_time, bid, ask in quotes_list:
            if q_time <= time:
                result = (bid, ask)
            else:
                break

        return result


class Trade:
    """Represents a single trade with all associated data."""

    def __init__(self, time, symbol, side, price, quantity, bid, ask):
        self.time = time
        self.symbol = symbol
        self.side = side  # 'B' or 'S'
        self.price = price
        self.quantity = quantity
        self.bid = bid
        self.ask = ask
        self.liquidity = self._calculate_liquidity()

    def _calculate_liquidity(self):
        """Determine if trade is Passive (P) or Aggressive (A)."""
        if self.side == 'B':
            # Buy: Passive if price <= BID, Aggressive if price >= ASK
            if self.price <= self.bid:
                return 'P'
            else:
                return 'A'
        else:  # Sell
            # Sell: Passive if price >= ASK, Aggressive if price <= BID
            if self.price >= self.ask:
                return 'P'
            else:
                return 'A'


class InventoryManager:
    """Manages inventory and trade pairing in FIFO order."""

    def __init__(self):
        # Map from symbol to deque of opening trades
        # Positive inventory = long (bought), negative = short (sold)
        self.open_positions = defaultdict(deque)

    def process_trade(self, trade):
        """Process a trade and generate paired trades.

        Returns a list of paired trade dictionaries.
        """
        paired_trades = []
        symbol = trade.symbol
        quantity = trade.quantity

        # Check if this trade opens or closes positions
        if len(self.open_positions[symbol]) == 0:
            # No open positions, this is an opening trade
            self.open_positions[symbol].append(trade)
        else:
            # Check the current inventory direction
            first_open = self.open_positions[symbol][0]

            # If same side as existing positions, it's opening
            if trade.side == first_open.side:
                self.open_positions[symbol].append(trade)
            else:
                # Opposite side, this is closing
                remaining_quantity = quantity

                while remaining_quantity > 0 and len(self.open_positions[symbol]) > 0:
                    opening_trade = self.open_positions[symbol][0]

                    # Determine how much to pair
                    paired_quantity = min(remaining_quantity, opening_trade.quantity)

                    # Create paired trade record
                    paired_trade = self._create_paired_trade(
                        opening_trade, trade, paired_quantity
                    )
                    paired_trades.append(paired_trade)

                    # Update quantities
                    remaining_quantity -= paired_quantity
                    opening_trade.quantity -= paired_quantity

                    # Remove opening trade if fully consumed
                    if opening_trade.quantity == 0:
                        self.open_positions[symbol].popleft()

                # If there's remaining quantity, it flips the inventory
                if remaining_quantity > 0:
                    # Create a new opening trade with the remaining quantity
                    new_opening = Trade(
                        trade.time, trade.symbol, trade.side, trade.price,
                        remaining_quantity, trade.bid, trade.ask
                    )
                    self.open_positions[symbol].append(new_opening)

        return paired_trades

    def _create_paired_trade(self, opening_trade, closing_trade, quantity):
        """Create a paired trade record."""
        # Determine buy and sell prices
        if opening_trade.side == 'B':
            buy_price = opening_trade.price
            sell_price = closing_trade.price
        else:
            buy_price = closing_trade.price
            sell_price = opening_trade.price

        # Calculate PNL
        pnl = quantity * (sell_price - buy_price)

        return {
            'open_time': opening_trade.time,
            'close_time': closing_trade.time,
            'symbol': opening_trade.symbol,
            'quantity': quantity,
            'pnl': pnl,
            'open_side': opening_trade.side,
            'close_side': closing_trade.side,
            'open_price': opening_trade.price,
            'close_price': closing_trade.price,
            'open_bid': opening_trade.bid,
            'close_bid': closing_trade.bid,
            'open_ask': opening_trade.ask,
            'close_ask': closing_trade.ask,
            'open_liquidity': opening_trade.liquidity,
            'close_liquidity': closing_trade.liquidity
        }


def parse_quotes_file(filename):
    """Parse the quotes file and return a QuoteTracker."""
    tracker = QuoteTracker()

    try:
        with open(filename, 'r') as f:
            # Skip header line
            header = f.readline()

            for line_num, line in enumerate(f, start=2):
                line = line.strip()
                if not line:
                    continue

                try:
                    parts = line.split(',')
                    if len(parts) != 4:
                        sys.stderr.write(
                            f"Warning: Invalid quote line {line_num}: wrong number of fields\n"
                        )
                        continue

                    time = int(parts[0])
                    symbol = parts[1].strip()
                    bid = float(parts[2])
                    ask = float(parts[3])

                    if ask <= bid:
                        sys.stderr.write(
                            f"Warning: Invalid quote line {line_num}: ASK must be > BID\n"
                        )
                        continue

                    tracker.add_quote(time, symbol, bid, ask)

                except (ValueError, IndexError) as e:
                    sys.stderr.write(
                        f"Warning: Could not parse quote line {line_num}: {e}\n"
                    )
                    continue

    except IOError as e:
        sys.stderr.write(f"Error: Could not read quotes file: {e}\n")
        sys.exit(1)

    return tracker


def process_trades_file(filename, quote_tracker):
    """Process trades file and return list of paired trades."""
    inventory_manager = InventoryManager()
    all_paired_trades = []

    try:
        with open(filename, 'r') as f:
            # Skip header line
            header = f.readline()

            for line_num, line in enumerate(f, start=2):
                line = line.strip()
                if not line:
                    continue

                try:
                    parts = line.split(',')
                    if len(parts) != 5:
                        sys.stderr.write(
                            f"Warning: Invalid trade line {line_num}: wrong number of fields\n"
                        )
                        continue

                    time = int(parts[0])
                    symbol = parts[1].strip()
                    side = parts[2].strip().upper()
                    price = float(parts[3])
                    quantity = int(parts[4])

                    if side not in ['B', 'S']:
                        sys.stderr.write(
                            f"Warning: Invalid trade line {line_num}: side must be B or S\n"
                        )
                        continue

                    if price <= 0 or quantity <= 0:
                        sys.stderr.write(
                            f"Warning: Invalid trade line {line_num}: price and quantity must be positive\n"
                        )
                        continue

                    # Get prevailing quote
                    quote = quote_tracker.get_quote_at_time(symbol, time)
                    if quote is None:
                        sys.stderr.write(
                            f"Warning: No quote data for {symbol} at time {time}, skipping trade\n"
                        )
                        continue

                    bid, ask = quote

                    # Create trade object
                    trade = Trade(time, symbol, side, price, quantity, bid, ask)

                    # Process trade and get any paired trades
                    paired_trades = inventory_manager.process_trade(trade)
                    all_paired_trades.extend(paired_trades)

                except (ValueError, IndexError) as e:
                    sys.stderr.write(
                        f"Warning: Could not parse trade line {line_num}: {e}\n"
                    )
                    continue

    except IOError as e:
        sys.stderr.write(f"Error: Could not read trades file: {e}\n")
        sys.exit(1)

    return all_paired_trades


def format_float(value):
    """Format a float to 2 decimal places."""
    return f"{value:.2f}"


def output_paired_trades(paired_trades):
    """Output paired trades to stdout."""
    # Print header
    print("OPEN_TIME,CLOSE_TIME,SYMBOL,QUANTITY,PNL,OPEN_SIDE,CLOSE_SIDE,"
          "OPEN_PRICE,CLOSE_PRICE,OPEN_BID,CLOSE_BID,OPEN_ASK,CLOSE_ASK,"
          "OPEN_LIQUIDITY,CLOSE_LIQUIDITY")

    # Print each paired trade
    for pt in paired_trades:
        print(f"{pt['open_time']},"
              f"{pt['close_time']},"
              f"{pt['symbol']},"
              f"{pt['quantity']},"
              f"{format_float(pt['pnl'])},"
              f"{pt['open_side']},"
              f"{pt['close_side']},"
              f"{format_float(pt['open_price'])},"
              f"{format_float(pt['close_price'])},"
              f"{format_float(pt['open_bid'])},"
              f"{format_float(pt['close_bid'])},"
              f"{format_float(pt['open_ask'])},"
              f"{format_float(pt['close_ask'])},"
              f"{pt['open_liquidity']},"
              f"{pt['close_liquidity']}")


def main():
    """Main entry point."""
    if len(sys.argv) != 3:
        sys.stderr.write("Usage: python vatic_code_test.py [quote_file] [trade_file]\n")
        sys.exit(1)

    quotes_file = sys.argv[1]
    trades_file = sys.argv[2]

    # Parse quotes
    quote_tracker = parse_quotes_file(quotes_file)

    # Process trades and generate paired trades
    paired_trades = process_trades_file(trades_file, quote_tracker)

    # Output results
    output_paired_trades(paired_trades)


if __name__ == '__main__':
    main()
