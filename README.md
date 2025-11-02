# VATIC LABS Trade Pairing Analysis

## Overview

This program analyzes historical price quotes and trades to identify paired trades and calculate their profitability. It implements a First-In-First-Out (FIFO) inventory management system that matches opening and closing trades for multiple securities.

## Python Version

**Tested with Python 3.8+** (Compatible with Python 2.7 with minor modifications)

The code is written for Python 3 but can be adapted for Python 2.7 by:
- Changing print statements if needed
- Adjusting string formatting if f-strings cause issues

## Implementation Time

**Estimated development time: 3-4 hours**
- Core algorithm implementation: 2 hours
- Error handling and edge cases: 1 hour
- Testing and documentation: 1 hour

## Usage

```bash
python vatic_code_test.py [quote_file] [trade_file] > [output_file]
```

### Example:
```bash
python vatic_code_test.py test_quotes.csv test_trades.csv > output.csv
```

## Algorithm Description

### 1. Quote Processing
- Parses the quotes file to build a time-series database of bid/ask prices per symbol
- Maintains quotes in chronological order for efficient lookup
- For any trade at time T, finds the most recent quote at or before T

### 2. Liquidity Classification
For each trade, determines if it's Passive (P) or Aggressive (A):
- **Buy trades:**
  - Passive (P): price ≤ BID (providing liquidity)
  - Aggressive (A): price ≥ ASK (taking liquidity)
- **Sell trades:**
  - Passive (P): price ≥ ASK (providing liquidity)
  - Aggressive (A): price ≤ BID (taking liquidity)

### 3. FIFO Inventory Management
- Maintains separate inventory queues for each symbol
- **Opening trades:** Increase inventory magnitude (first trade or same direction as current position)
- **Closing trades:** Decrease inventory magnitude (opposite direction)

### 4. Trade Pairing Logic
When a closing trade occurs:
1. Match against the oldest opening trade (FIFO)
2. Pair the minimum quantity between opening and closing trades
3. Generate a paired trade record
4. Update remaining quantities
5. If closing trade has remaining quantity, continue pairing with next opening trades
6. If closing trade quantity exceeds all open positions, the remainder becomes a new opening trade (inventory flip)

### 5. PNL Calculation
For each paired trade:
```
PNL = quantity × (sell_price - buy_price)
```

## Assumptions

1. **Data Format:** Input files follow the CSV format specified in the exercise
2. **Time Ordering:** Times are non-negative integers in non-descending order
3. **Quote Precedence:** When a quote update and trade occur at the same time, the quote update is applied first
4. **Price Precision:** All prices have at most 2 decimal places
5. **Short Selling:** The system allows short selling (negative inventory)
6. **Missing Quotes:** If a trade references a symbol with no quote data, that trade is skipped

## Error Handling Strategy

The program implements robust error handling to deal with corrupted input data:

### Quote File Errors
- **Wrong number of fields:** Line is skipped with warning
- **Invalid numeric values:** Line is skipped with warning
- **Invalid quote (ASK ≤ BID):** Line is skipped with warning

### Trade File Errors
- **Wrong number of fields:** Line is skipped with warning
- **Invalid side (not B or S):** Line is skipped with warning
- **Invalid numeric values:** Line is skipped with warning
- **Negative/zero prices or quantities:** Line is skipped with warning
- **Missing quote data:** Trade is skipped with warning

### Recovery Logic
- All errors are logged to stderr with line numbers
- Program continues processing subsequent valid lines
- Only valid paired trades are output
- The program does not crash on corrupted data

## Test Cases

### Basic Test (test_quotes.csv, test_trades.csv)
Tests the example from the problem description:
- ABC: Buy 500 shares, then sell 200, then sell 300
- DEF: Sell 200 shares (remains open, no output)
- Expected output: 2 paired trades for ABC

### Comprehensive Test (test_quotes_comprehensive.csv, test_trades_comprehensive.csv)
Tests additional scenarios:
- Multiple symbols with overlapping trades
- Short positions (sell before buy)
- Inventory flips (closing more than open position)
- Multiple opening trades for same symbol

### Corrupted Data Test (test_quotes_corrupted.csv, test_trades_corrupted.csv)
Tests error handling:
- Invalid CSV fields
- Invalid data types
- Invalid side codes
- Missing quote data for symbols
- Invalid quotes (ASK ≤ BID)

## Code Structure

### Classes

#### `QuoteTracker`
Manages historical bid/ask prices for all symbols
- `add_quote(time, symbol, bid, ask)`: Add a quote update
- `get_quote_at_time(symbol, time)`: Retrieve prevailing quote at specific time

#### `Trade`
Represents a single trade with all associated data
- Automatically calculates liquidity tag (P/A) based on price vs bid/ask

#### `InventoryManager`
Manages FIFO inventory and generates paired trades
- `process_trade(trade)`: Process a trade and return list of paired trades
- Maintains separate FIFO queues per symbol
- Handles inventory flips

### Functions

- `parse_quotes_file(filename)`: Parse quotes CSV and return QuoteTracker
- `process_trades_file(filename, quote_tracker)`: Process trades and return paired trades
- `output_paired_trades(paired_trades)`: Format and output results to stdout
- `main()`: Entry point and command-line argument handling

## Performance Considerations

### Time Complexity
- **Quote lookup:** O(Q) per trade where Q is number of quotes for that symbol
  - Could be optimized to O(log Q) with binary search
  - Current linear search is simple and readable
- **Trade processing:** O(N) where N is number of trades
- **Overall:** O(N × Q) where N is trades and Q is average quotes per symbol

### Space Complexity
- O(Q + O) where Q is total quotes and O is maximum open positions
- Separate data structures per symbol for isolation

### Optimization Notes
1. Quote lookup could use binary search for better performance with large quote histories
2. Current implementation prioritizes code clarity and correctness
3. For production use with millions of quotes, consider indexing strategies

## Output Format

CSV format with the following columns:
- `OPEN_TIME`: Time of opening trade (integer)
- `CLOSE_TIME`: Time of closing trade (integer)
- `SYMBOL`: Stock symbol (string)
- `QUANTITY`: Number of shares paired (integer)
- `PNL`: Profit/Loss for this pair (float, 2 decimals)
- `OPEN_SIDE`: Side of opening trade (B/S)
- `CLOSE_SIDE`: Side of closing trade (B/S)
- `OPEN_PRICE`: Price of opening trade (float, 2 decimals)
- `CLOSE_PRICE`: Price of closing trade (float, 2 decimals)
- `OPEN_BID`: Prevailing bid at opening time (float, 2 decimals)
- `CLOSE_BID`: Prevailing bid at closing time (float, 2 decimals)
- `OPEN_ASK`: Prevailing ask at opening time (float, 2 decimals)
- `CLOSE_ASK`: Prevailing ask at closing time (float, 2 decimals)
- `OPEN_LIQUIDITY`: Liquidity tag of opening trade (P/A)
- `CLOSE_LIQUIDITY`: Liquidity tag of closing trade (P/A)

## Edge Cases Handled

1. **Empty inventory:** First trade always opens a position
2. **Inventory flip:** Closing trade larger than all open positions
3. **Multiple pairs from one trade:** Single large closing trade can close multiple opening trades
4. **Partial fills:** Opening trade only partially closed, maintains FIFO position
5. **Missing quotes:** Trades without corresponding quote data are skipped
6. **Short selling:** Sell-first trades are handled correctly
7. **Same-time events:** Quotes take precedence over trades at same timestamp

## Known Limitations

1. Quote lookup is linear O(Q) - could be improved with binary search
2. Does not validate that trades occur within reasonable spread ranges
3. Assumes input files fit in memory
4. Does not handle concurrent trades at exact same timestamp for same symbol

## Future Enhancements

If this were production code, consider:
1. Binary search for quote lookups
2. Streaming processing for very large files
3. Position limits and risk checks
4. More detailed trade analytics (holding period, Sharpe ratio, etc.)
5. Support for partial fills and trade amendments
6. Market hours validation
7. Performance profiling and optimization

## Testing

Run the included test cases:

```bash
# Basic test (from problem description)
python vatic_code_test.py test_quotes.csv test_trades.csv

# Comprehensive test
python vatic_code_test.py test_quotes_comprehensive.csv test_trades_comprehensive.csv

# Error handling test
python vatic_code_test.py test_quotes_corrupted.csv test_trades_corrupted.csv 2>&1
```

Expected outputs are included in comments within test files.

## Contact

For questions or issues, please contact the development team.

---

**Code Style:** PEP 8 compliant with comprehensive docstrings
**License:** Proprietary - VATIC LABS Coding Exercise
**Author:** Coding Exercise Submission
